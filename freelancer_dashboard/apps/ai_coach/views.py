from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.conf import settings
from .models import AIConversation, AIMessage
import json
import logging

logger = logging.getLogger(__name__)


DEMO_RESPONSES = {
    'client': "**Getting More Clients** 🚀\n\n1. **Optimize your LinkedIn** — Add a clear headline like 'Freelance Web Developer | React & Django Expert'\n2. **Leverage Upwork, Toptal & Freelancer.in** — Complete your profile 100% and take skill tests\n3. **Cold outreach** — Email 5 potential clients daily with personalized pitches\n4. **Referral program** — Ask happy clients to refer you (offer 10% discount)\n5. **Content marketing** — Write 2 articles/week showcasing your expertise\n\nThe key is consistency. Start with ONE channel and master it!",
    'pricing': "**Pricing Strategy for Freelancers** 💰\n\n**Don't charge by hour — charge by value!**\n\n• Junior (0-2 yrs): ₹1,500–3,500/hr\n• Mid-level (2-5 yrs): ₹3,500–7,500/hr\n• Senior (5+ yrs): ₹7,500–15,000/hr\n• Specialist/Niche Expert: ₹12,000–25,000/hr\n\n**How to raise rates:**\n1. Increase 15-20% with each new client\n2. Anchor with a high package, make middle seem reasonable\n3. Always present 3 pricing tiers\n4. Stop discounting — offer more value instead\n\n*Pro tip: For Indian clients, monthly retainers (₹30,000–₹1,50,000/month) are more stable than hourly billing.*",
    'proposal': "**Writing Winning Proposals** ✍️\n\n**Structure:**\n1. Hook (address their specific problem)\n2. Your understanding of the project\n3. Your proposed solution\n4. Timeline & milestones\n5. Social proof (1-2 relevant case studies)\n6. Clear pricing with ROI justification\n7. Strong CTA\n\n**Golden rules:**\n• Keep it under 1 page\n• Talk about THEM, not you\n• Show you researched their business\n• Include a question to start conversation",
    'rate': "**Increasing Your Hourly Rate** 📈\n\n**6 proven strategies:**\n1. **Specialize deeper** — Niche experts earn 2-3x generalists\n2. **Build authority** — Speak at events, write case studies\n3. **Track ROI** — Show clients the value you delivered (e.g., 'Increased conversions 40%')\n4. **Raise rates for new clients first** — Test the market\n5. **Package your services** — Monthly retainers > hourly work\n6. **Raise existing clients 10-15% annually** — Frame it positively\n\n**INR Benchmarks for Indian Freelancers:**\n• Entry level: ₹500–1,500/hr\n• Mid-level: ₹1,500–5,000/hr\n• Expert: ₹5,000–15,000/hr\n• International clients: 3-5x higher rates\n\n**The secret:** clients pay for confidence and results, not time!",
    'difficult': "**Managing Difficult Clients** 🛡️\n\n**Prevention is better than cure:**\n• Clear contract with scope of work\n• Define revision rounds upfront\n• Require 50% deposit before starting\n• Set response time expectations\n\n**When issues arise:**\n1. Document everything in writing\n2. Stay calm and professional always\n3. Refer to the contract\n4. Offer solutions, not excuses\n5. Know when to fire a client (some aren't worth it)\n\n**Red flags to avoid:** No budget clarity, wants free samples, rude in first message",
    'tax': "**Freelance Tax & Finance (India)** 🏦\n\n**Stay organized to save money:**\n1. **Separate accounts** — Never mix personal and business funds\n2. **Save 25-30%** — Set aside for advance tax payments\n3. **Track deductions** — Home office, software, hardware, internet are deductible under Section 44AD\n4. **File ITR** — Freelancers must file ITR-4 (Presumptive Income Scheme)\n5. **GST Registration** — Required if annual turnover exceeds ₹20 lakhs\n6. **Hire a CA** — They pay for themselves in saved taxes\n\n*Consult a Chartered Accountant for advice specific to your situation.*",
    'contract': "**Contract Essentials** 📜\n\n**A good contract protects you AND the client:**\n1. **Scope of Work** — Be specific to avoid 'scope creep'\n2. **Payment Terms** — When is the invoice due? (Net 15/30?)\n3. **Kill Fee** — What happens if the project is cancelled mid-way?\n4. **Copyright** — When does ownership transfer to the client? (Ideally after full payment)\n5. **Dispute Resolution** — How will you handle disagreements?\n\n*Always get it signed BEFORE starting any work.*",
    'networking': "**Effective Networking** 🤝\n\n**It's about relationships, not just jobs:**\n1. **Give first** — Offer help or advice without expecting anything\n2. **Follow up** — Stay in touch with past clients every 3-6 months\n3. **Niche communities** — Join Slack groups or forums where your target clients hang out\n4. **Be a connector** — If you can't help, refer a colleague. They'll remember you\n5. **Update your portfolio** — Share your latest wins on social media regularly",
    'default': "**AI Business Coach** 🤖\n\nI'm here to help you grow your freelance business in India! Here are some topics I can help with:\n\n• 🎯 **Getting more clients** — strategies & outreach\n• 💰 **Pricing your services** — value-based pricing in ₹\n• ✍️ **Writing proposals** — win more projects\n• 📈 **Growing your income** — scaling strategies\n• 🛡️ **Handling difficult clients** — conflict resolution\n• 🏦 **Taxes & Finance** — ITR, GST, bookkeeping\n• 📜 **Contracts** — legal protection basics\n• 🤝 **Networking** — building relationships\n\nWhat specific challenge are you facing today?"
}


def get_demo_response(message):
    msg_lower = message.lower()
    if any(word in msg_lower for word in ['client', 'more work', 'find work', 'get work']):
        return DEMO_RESPONSES['client']
    elif any(word in msg_lower for word in ['pric', 'rate', 'charge', 'cost', 'fee']):
        return DEMO_RESPONSES['pricing']
    elif any(word in msg_lower for word in ['proposal', 'pitch', 'bid']):
        return DEMO_RESPONSES['proposal']
    elif any(word in msg_lower for word in ['increase', 'raise', 'hourly', 'salary']):
        return DEMO_RESPONSES['rate']
    elif any(word in msg_lower for word in ['difficult', 'bad client', 'problem client', 'manage']):
        return DEMO_RESPONSES['difficult']
    elif any(word in msg_lower for word in ['tax', 'finance', 'money', 'save', 'accountant']):
        return DEMO_RESPONSES['tax']
    elif any(word in msg_lower for word in ['contract', 'legal', 'agreement', 'sign']):
        return DEMO_RESPONSES['contract']
    elif any(word in msg_lower for word in ['network', 'relationship', 'connect', 'referral']):
        return DEMO_RESPONSES['networking']
    else:
        return DEMO_RESPONSES['default']


@login_required
def ai_chat(request):
    conversations = AIConversation.objects.filter(user=request.user)
    conversation_id = request.GET.get('conv')
    active_conversation = None
    messages_list = AIMessage.objects.none()

    if conversation_id:
        try:
            active_conversation = AIConversation.objects.get(pk=conversation_id, user=request.user)
            messages_list = active_conversation.messages.all().order_by('created_at')
        except (AIConversation.DoesNotExist, ValueError):
            pass

    context = {
        'conversations': conversations,
        'current_conversation': active_conversation,
        'messages_list': messages_list,
        'page_title': 'AI Coach',
        'has_openai': bool(settings.OPENAI_API_KEY),
    }
    return render(request, 'ai_coach/chat.html', context)


@login_required
@require_POST
def ai_send(request):
    try:
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON in request body'}, status=400)
            
        user_message = data.get('message', '').strip()
        conversation_id = data.get('conversation_id')

        if not user_message:
            return JsonResponse({'error': 'Empty message'}, status=400)

        # Get or create conversation
        conversation = None
        if conversation_id and str(conversation_id).strip():
            try:
                conversation = AIConversation.objects.get(pk=conversation_id, user=request.user)
            except (AIConversation.DoesNotExist, ValueError):
                pass
        
        if not conversation:
            conversation = AIConversation.objects.create(user=request.user, title=user_message[:60])

        # Save user message
        AIMessage.objects.create(conversation=conversation, role='user', content=user_message)

        # Generate AI response
        ai_response = ''
        error_msg = None
        
        if settings.OPENAI_API_KEY:
            try:
                from openai import OpenAI
                client = OpenAI(api_key=settings.OPENAI_API_KEY)
                history = conversation.messages.all().order_by('created_at')
                chat_messages = [
                    {
                        'role': 'system',
                        'content': (
                            'You are LancerFlow AI Coach, an expert business consultant for Indian freelancers. '
                            'IMPORTANT: Always use Indian Rupees (₹ / INR) for ALL monetary values — never use $ or USD. '
                            'Provide strategic advice on growing a freelance business, managing clients, and optimizing workflows. '
                            'Reference Indian tax laws (ITR-4, Presumptive Taxation, GST) when discussing finance. '
                            'Guidelines: Be concise, actionable, and professional. Use markdown for clarity.'
                        )
                    }
                ]
                for msg in history:
                    chat_messages.append({'role': msg.role, 'content': msg.content})

                response = client.chat.completions.create(
                    model='gpt-3.5-turbo',
                    messages=chat_messages,
                    max_tokens=600,
                    temperature=0.7,
                )
                ai_response = response.choices[0].message.content
            except Exception as e:
                logger.error(f"AI Coach Integration Error: {str(e)}", exc_info=True)
                error_msg = f"AI Service error (falling back to demo mode)."
                ai_response = get_demo_response(user_message)
        else:
            ai_response = get_demo_response(user_message)

        # Save AI response
        AIMessage.objects.create(conversation=conversation, role='assistant', content=ai_response)

        return JsonResponse({
            'success': True,
            'response': ai_response,
            'error_info': error_msg,
            'conversation_id': conversation.pk,
            'conversation_title': conversation.title,
        })

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def ai_new_chat(request):
    return redirect('ai_chat')


@login_required
def ai_delete_conversation(request, pk):
    conversation = get_object_or_404(AIConversation, pk=pk, user=request.user)
    if request.method == 'POST':
        conversation.delete()
    return redirect('ai_chat')
