# Setting up Gemini API

The chatbot now supports **Google Gemini API** as an alternative to OpenAI!

## How to Get a Free Gemini API Key

1. **Visit Google AI Studio**
   - Go to: https://makersuite.google.com/app/apikey
   - Or: https://aistudio.google.com/app/apikey

2. **Sign in with your Google Account**
   - Use any Google account (Gmail, etc.)

3. **Create API Key**
   - Click "Create API Key" button
   - Select or create a Google Cloud project (free tier available)
   - Copy the generated API key

4. **Add to your project**
   - Open `backend/.env` file (create if doesn't exist)
   - Add this line:
     ```
     GEMINI_API_KEY=your-api-key-here
     ```

## Gemini Free Tier Benefits

✅ **15 requests per minute** (free tier)  
✅ **1 million tokens per day** (free tier)  
✅ **No credit card required**  
✅ **Latest AI models** (Gemini 1.5 Flash, etc.)

## How It Works

The chatbot will automatically:
1. Try **OpenAI** first (if `OPENAI_API_KEY` is set)
2. Fallback to **Gemini** (if `GEMINI_API_KEY` is set)
3. Return sources only (if no API key is configured)

## Testing

After adding your Gemini API key:

1. Restart the server:
   ```powershell
   cd backend
   # Stop old server
   Stop-Process -Name uvicorn
   
   # Start new server
   .venv\Scripts\uvicorn.exe app.main:app --host 0.0.0.0 --port 8000
   ```

2. Open the chatbot UI:
   ```
   frontend/demo-working.html
   ```

3. Ask any question - it will use Gemini to generate intelligent responses!

## Available Models

You can configure which Gemini model to use in `.env`:

```
GEMINI_MODEL=gemini-1.5-flash    # Fast and efficient (default)
# or
GEMINI_MODEL=gemini-1.5-pro      # More capable but slower
```

## Comparison: OpenAI vs Gemini

| Feature | OpenAI (GPT) | Gemini |
|---------|-------------|---------|
| Free Tier | ❌ No (requires billing) | ✅ Yes |
| Requests/min | Varies by plan | 15 (free) / 60+ (paid) |
| Quality | Excellent | Excellent |
| Setup | Credit card required | No credit card |

## Troubleshooting

**Error: "API key not valid"**
- Make sure you copied the entire key
- Check for extra spaces in `.env` file
- Try regenerating the key in AI Studio

**Error: "Resource exhausted"**
- You've hit the free tier limit (15 req/min)
- Wait 1 minute and try again
- Consider upgrading to paid tier

**Server not using Gemini**
- Restart the server after adding the key
- Check `.env` file is in `backend/` directory
- Verify the key starts with `AI...`

## Support

For more info: https://ai.google.dev/docs
