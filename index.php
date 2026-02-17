#!/bin/bash

echo "🚀 Deploying Super AI Bot to Render..."

# Check if render CLI is installed
if ! command -v render &> /dev/null; then
    echo "Installing Render CLI..."
    curl -o render https://cli.render.com/install.sh | sh
fi

# Deploy to Render
render deploy

echo "✅ Deployment initiated!"
echo "📝 Don't forget to set environment variables in Render dashboard:"
echo "   - BOT_TOKEN"
echo "   - OPENAI_KEY"