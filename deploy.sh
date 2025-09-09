#!/bin/bash

echo "🚀 Starting deployment process..."

# Check if we're in the right directory
if [ ! -f "main.py" ] || [ ! -d "querylens" ]; then
    echo "❌ Error: Please run this script from the project root directory"
    exit 1
fi

echo "📁 Project structure verified"

# Deploy frontend to Vercel
echo "🌐 Deploying frontend to Vercel..."
cd querylens

if command -v vercel &> /dev/null; then
    echo "✅ Vercel CLI found"
    echo "📤 Starting Vercel deployment..."
    vercel --prod
else
    echo "❌ Vercel CLI not found. Please install it first:"
    echo "   npm install -g vercel"
    echo "   Then run: vercel"
fi

cd ..

echo ""
echo "🎯 Next steps:"
echo "1. Set environment variables in Vercel dashboard:"
echo "   - OPENROUTER_API_KEY"
echo "   - NEXT_PUBLIC_APP_URL"
echo ""
echo "2. Deploy backend to Railway/Render/Heroku:"
echo "   - See DEPLOYMENT.md for detailed instructions"
echo ""
echo "3. Update frontend to use backend URL"
echo ""
echo "✅ Frontend deployment initiated!"
