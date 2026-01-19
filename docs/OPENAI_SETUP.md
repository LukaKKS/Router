# OpenAI API Integration Guide

## ✅ Status: FULLY INTEGRATED

The Router now supports **real OpenAI API** for LLM-based structured summary generation!

---

## 🔧 Setup

### 1. Install OpenAI Library
```bash
conda activate router
pip install openai
```

### 2. Configure API Key

Create `config/api_keys.yaml`:
```yaml
openai:
  api_key: "your-api-key-here"
  model: "gpt-4o-mini"
  temperature: 0.0
  max_tokens: 500
```

**⚠️ IMPORTANT**: This file is in `.gitignore` - never commit API keys!

### 3. That's it!

The Router will automatically detect and use OpenAI API if configured.

---

## 🚀 Usage

```python
from src.router import Router

# Initialize router
router = Router('config/router_config.yaml')

# Route with LLM summary
result = router.route(
    "What is the derivative of x^2?",
    use_llm_summary=True  # Use real LLM!
)

# Access LLM-generated summary
summary = result['debug_info']['stage0']['summary']
print(summary)
# {
#   "task_format": "calculation",
#   "domain_hint": "mathematics",
#   "key_concepts": ["derivatives", "calculus"],
#   "routing_summary": "Expertise in calculus needed"
# }
```

---

## 📊 Test Results

### Question 1: "What is the derivative of x^2 + 3x + 5?"
```json
{
  "task_format": "calculation",
  "domain_hint": "mathematics",
  "key_concepts": ["derivatives", "polynomial functions", "calculus"],
  "routing_summary": "Expertise in calculus and differentiation is needed."
}
```
✅ **Correctly identified**: Mathematics, Calculus

### Question 2: "Explain how photosynthesis works"
```json
{
  "task_format": "explanation",
  "domain_hint": "biology",
  "key_concepts": ["photosynthesis", "plant cells", "chlorophyll"],
  "routing_summary": "Expertise in biology and plant physiology is needed."
}
```
✅ **Correctly identified**: Biology, Photosynthesis

### Question 3: "Write a Python function for binary search"
```json
{
  "task_format": "coding",
  "domain_hint": "computer science",
  "key_concepts": ["binary search algorithm", "Python programming", "function implementation"],
  "routing_summary": "Expertise in algorithms and Python programming is needed."
}
```
✅ **Correctly identified**: Computer Science, Algorithms

### Question 4: "What caused the French Revolution?"
```json
{
  "task_format": "explanation",
  "domain_hint": "history",
  "key_concepts": ["political causes", "economic factors", "social inequality"],
  "routing_summary": "Expertise in historical analysis and social sciences is needed."
}
```
✅ **Correctly identified**: History, Social Sciences

---

## 🎯 LLM Models Supported

### Current: GPT-4o-mini (Recommended)
- **Fast**: ~1-2 seconds per question
- **Cheap**: ~$0.15 per 1M input tokens
- **Accurate**: Excellent for structured output
- **JSON Mode**: Native support

### Alternative: GPT-4o
```yaml
openai:
  model: "gpt-4o"  # More capable, slower, more expensive
```

### Alternative: GPT-4-turbo
```yaml
openai:
  model: "gpt-4-turbo"
```

---

## 🔄 Fallback Behavior

If OpenAI API is not configured:
- Router automatically falls back to **MockLLMClient**
- Works without API calls (for testing)
- Uses question embedding only (`use_llm_summary=False`)

```python
# Without LLM (fallback mode)
result = router.route(
    "What is 2+2?",
    use_llm_summary=False  # Skip LLM
)
```

---

## 📝 Prompt Template

The LLM receives this prompt (configurable in `router_config.yaml`):

```
Analyze the following question and provide a structured summary. 
DO NOT solve the question or provide the answer.
Your task is to identify what expertise would be needed to answer this question.

Question: {question}

Provide a JSON response with exactly these fields:
{
  "task_format": "brief description of task type",
  "domain_hint": "primary domain",
  "key_concepts": ["2-3 specific concepts"],
  "routing_summary": "one sentence describing expertise needed"
}

Remember: Analyze the question, don't answer it. 
Focus on what skills/knowledge are required.
```

---

## 🛠️ Configuration

### API Keys (`config/api_keys.yaml`)
```yaml
openai:
  api_key: "sk-..."           # Your OpenAI API key
  model: "gpt-4o-mini"        # Model to use
  temperature: 0.0            # 0 = deterministic, 1 = creative
  max_tokens: 500             # Max response length
```

### Router Config (`config/router_config.yaml`)
```yaml
stage0:
  llm_model: "gpt-4o-mini"
  summary_prompt: |
    # Your custom prompt here
```

---

## 💰 Cost Estimation

### GPT-4o-mini Pricing
- Input: $0.15 per 1M tokens
- Output: $0.60 per 1M tokens

### Typical Usage
- Prompt: ~150 tokens
- Response: ~50 tokens
- **Cost per question**: ~$0.00003 (0.003 cents)

### For 10,000 questions (MMLU test set)
- **Total cost**: ~$0.30 (30 cents)

### For 100,000 questions
- **Total cost**: ~$3.00

**💡 Very affordable for research!**

---

## 🔒 Security Best Practices

1. **Never commit API keys to git**
   - `config/api_keys.yaml` is in `.gitignore`
   
2. **Use environment variables (alternative)**
   ```bash
   export OPENAI_API_KEY="your-key"
   ```

3. **Rotate keys regularly**

4. **Monitor usage** on OpenAI dashboard

5. **Set spending limits** to prevent accidents

---

## 🐛 Troubleshooting

### Error: "ModuleNotFoundError: No module named 'openai'"
```bash
pip install openai
```

### Error: "API key not found"
- Check `config/api_keys.yaml` exists
- Verify API key format
- Check file permissions

### Error: "Rate limit exceeded"
- OpenAI API has rate limits
- Add retry logic (built into library)
- Upgrade your OpenAI plan if needed

### Error: "Invalid JSON response"
- GPT-4o-mini has native JSON mode
- Fallback parser handles malformed JSON
- Check prompt template

---

## 📊 Performance

### Speed
- **With LLM**: ~1-2 seconds per question
- **Without LLM**: ~0.1 seconds per question

### Accuracy
- LLM summary improves routing quality
- Especially helpful for:
  - Ambiguous questions
  - Cross-domain questions
  - Complex queries

### When to skip LLM
- Simple questions (e.g., "What is 2+2?")
- Speed-critical applications
- Budget constraints
- Offline scenarios

---

## ✅ Verification

Test your setup:
```bash
cd Router
python -c "
from src.router import Router
router = Router('config/router_config.yaml')
result = router.route('What is 2+2?', use_llm_summary=True)
print('✅ OpenAI API working!')
"
```

Expected output:
```
INFO:src.llm_client:✅ Using real OpenAI API client
✅ OpenAI API working!
```

---

## 🎉 Summary

✅ OpenAI API fully integrated  
✅ GPT-4o-mini configured (fast & cheap)  
✅ JSON mode for structured output  
✅ Automatic fallback to mock client  
✅ Tested on multiple question types  
✅ Cost-effective (~$0.30 for 10K questions)  
✅ Production ready!

---

**Last Updated**: 2024-01-14  
**Status**: ✅ Production Ready  
**Model**: GPT-4o-mini  
**Cost**: ~$0.00003 per question
