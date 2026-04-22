# LancerFlow Deployment Guide

Follow these steps to launch **LancerFlow** live on **Render.com**.

## 1. Prepare Your Repository
1.  Ensure all changes are committed and pushed to your **GitHub** repository.
2.  Your repo must include:
    -   `requirements.txt` (updated with gunicorn)
    -   `Procfile`
    -   `runtime.txt`
    -   `config/settings.py` (hardened for production)

## 2. Create a Web Service on Render
1.  Log in to [Render.com](https://render.com).
2.  Click **New +** and select **Web Service**.
3.  Connect your GitHub repository.
4.  Configure the following:
    -   **Name**: `lancerflow`
    -   **Environment**: `Python 3`
    -   **Build Command**: `pip install -r requirements.txt && python manage.py collectstatic --noinput`
    -   **Start Command**: `gunicorn config.wsgi:application`

## 3. Environment Variables (CRITICAL)
Go to the **Environment** tab in Render and add the following:
-   `SECRET_KEY`: (A random long string, e.g., `your-secure-key-123`)
-   `DEBUG`: `False`
-   `OPENAI_API_KEY`: (Your OpenAI key for the AI Coach)
-   `ALLOWED_HOSTS`: `lancerflow.onrender.com` (use your actual Render URL)
-   `CSRF_TRUSTED_ORIGINS`: `https://lancerflow.onrender.com`
-   `PYTHON_VERSION`: `3.11.5`

## 4. Final Steps
1.  Render will build the app and run `collectstatic`.
2.  Once the build is "Live", go to your Render URL.
3.  **Create your account**: Register as a new user to start using the platform in production.

> [!TIP]
> **Database Persistence**: By default, Render's disk is ephemeral. To save your clients/projects permanently, please add a **Render PostgreSQL** database and update the `DATABASE_URL` in your environment variables.

> [!CAUTION]
> Never share your `.env` file or hardcode your `SECRET_KEY` in public repositories.
