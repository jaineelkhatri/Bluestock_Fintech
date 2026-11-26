@echo off
echo =====================================================================
echo  Bluestock FinTech Internship - GitHub Repository Upload Helper
echo =====================================================================
echo.

echo [1/4] Checking current directory...
cd /d "c:\Users\Jaineel\OneDrive\Desktop\Bluestock_intern"

echo [2/4] Verifying Git Status...
git status

echo.
echo [3/4] Ready to link GitHub Remote Repository.
echo Please create an empty repository named 'bluestock-fintech-data-analytics-internship'
echo on your GitHub profile: https://github.com/new
echo.
set /p REPO_URL="Enter your GitHub Repository URL (or press Enter for default: https://github.com/jaineelpavish/bluestock-fintech-data-analytics-internship.git): "

if "%REPO_URL%"=="" (
    set REPO_URL=https://github.com/jaineelpavish/bluestock-fintech-data-analytics-internship.git
)

echo.
echo Setting remote origin to %REPO_URL%...
git remote remove origin >nul 2>&1
git remote add origin %REPO_URL%

echo Setting default branch to main...
git branch -M main

echo.
echo [4/4] Pushing code to GitHub...
git push -u origin main

echo.
echo =====================================================================
echo  Completed! Check your GitHub repository online.
echo =====================================================================
pause
