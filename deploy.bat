@echo off
echo 🚀 Starting deployment process...

REM Check if we're in the right directory
if not exist "main.py" (
    echo ❌ Error: Please run this script from the project root directory
    pause
    exit /b 1
)

if not exist "querylens" (
    echo ❌ Error: Please run this script from the project root directory
    pause
    exit /b 1
)

echo 📁 Project structure verified

REM Deploy frontend to Vercel
echo 🌐 Deploying frontend to Vercel...
cd querylens

vercel --prod
if %errorlevel% neq 0 (
    echo ❌ Vercel CLI not found or deployment failed. Please install it first:
    echo    npm install -g vercel
    echo    Then run: vercel
)

cd ..

echo.
echo 🎯 Next steps:
echo 1. Set environment variables in Vercel dashboard:
echo    - OPENROUTER_API_KEY
echo    - NEXT_PUBLIC_APP_URL
echo.
echo 2. Deploy backend to Railway/Render/Heroku:
echo    - See DEPLOYMENT.md for detailed instructions
echo.
echo 3. Update frontend to use backend URL
echo.
echo ✅ Frontend deployment initiated!
pause
