# Deployment Guide

This guide covers deploying both the Next.js frontend and FastAPI backend.

## Frontend Deployment (Vercel)

### Prerequisites

- Node.js 18+ installed
- Vercel account (free at vercel.com)
- Vercel CLI installed: `npm install -g vercel`

### Steps

1. **Navigate to the frontend directory**:

   ```bash
   cd querylens
   ```

2. **Deploy to Vercel**:

   ```bash
   vercel
   ```

3. **Follow the prompts**:

   - Link to existing project or create new
   - Set project name
   - Confirm deployment settings

4. **Set Environment Variables** in Vercel Dashboard:

   - `OPENROUTER_API_KEY`: Your OpenRouter API key
   - `NEXT_PUBLIC_APP_URL`: Your deployed app URL

5. **Redeploy** after setting environment variables:
   ```bash
   vercel --prod
   ```

## Backend Deployment Options

### Option 1: Railway (Recommended - Free)

1. **Sign up** at [railway.app](https://railway.app)
2. **Connect your GitHub repository**
3. **Set environment variables**:
   - `OPENROUTER_API_KEY`: Your OpenRouter API key
4. **Deploy** - Railway will automatically detect Python and deploy

### Option 2: Render (Free)

1. **Sign up** at [render.com](https://render.com)
2. **Create new Web Service**
3. **Connect your GitHub repository**
4. **Configure**:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. **Set environment variables**:
   - `OPENROUTER_API_KEY`: Your OpenRouter API key

### Option 3: Heroku (Paid)

1. **Install Heroku CLI** and sign up
2. **Login and create app**:
   ```bash
   heroku login
   heroku create your-app-name
   ```
3. **Set environment variables**:
   ```bash
   heroku config:set OPENROUTER_API_KEY=your_key_here
   ```
4. **Deploy**:
   ```bash
   git add .
   git commit -m "Deploy to Heroku"
   git push heroku main
   ```

## Environment Variables

### Frontend (Vercel)

- `OPENROUTER_API_KEY`: Your OpenRouter API key
- `NEXT_PUBLIC_APP_URL`: Your deployed app URL

### Backend (Railway/Render/Heroku)

- `OPENROUTER_API_KEY`: Your OpenRouter API key

## Post-Deployment

1. **Update your frontend** to use the deployed backend URL
2. **Test all endpoints** to ensure they work
3. **Monitor logs** for any errors
4. **Set up custom domain** if needed

## Troubleshooting

### Common Issues

1. **CORS errors**: Ensure your backend allows your frontend domain
2. **API key not found**: Check environment variables are set correctly
3. **Build failures**: Verify all dependencies are in requirements.txt
4. **Port binding**: Ensure your app binds to `0.0.0.0` and uses `$PORT`

### Getting Help

- Check deployment platform logs
- Verify environment variables
- Test locally with the same configuration
- Check platform-specific documentation
