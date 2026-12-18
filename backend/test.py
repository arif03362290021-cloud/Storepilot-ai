from groq import Groq
import os
from dotenv import load_dotenv
load_dotenv()
c = Groq(api_key=os.getenv('GROQ_API_KEY'))
r = c.chat.completions.create(model='openai/gpt-oss-20b', messages=[{'role':'user','content':'hi'}])
print(r.choices[0].message.content)