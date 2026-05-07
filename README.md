# KazaAI: A Poultry Health Chatbot

#### Video Demo: [Link to Video Demo](<https://youtu.be/uLZeuYaRCvc>)

## Project Overview
**KazaAI** is a web-based chatbot I built to help poultry farmers. The goal of the project is to give farmers an easy way to figure out what might be wrong with their chickens without having to wait for a vet, which can be hard to find in rural areas.

I wanted to make something that could identify common diseases like Newcastle Disease or Bird Flu just by looking at the symptoms a farmer describes. By getting advice early, farmers can separate sick birds and save the rest of their flock. This is important because for many families, their chickens are their main source of income.

## How It Works

### 1. Multi-Language Support (English and Hausa)
Since many farmers in Nigeria speak Hausa, I made sure the app works in both English and Hausa. For now, it only supports these two languages, but I built the system in a way that makes it easy to add more languages (like Yoruba or Igbo) in the future if I develop the product further.

- **How Language Detection Works**: My code looks for common Hausa words like "da," "na," or "kaji" (which means chickens). If it sees enough of these words, it automatically switches to Hausa mode. This makes it much easier for farmers to explain what’s happening in the language they are most comfortable with without needing to click a "switch language" button.

### 2. The Diagnostic "Brain"
Instead of using a generic AI that might make up medical advice (hallucinations), I built a system that matches keywords against a trusted database.
- **The Knowledge Base**: I created a large JSON file that contains details about over 12 different poultry diseases. It has their names, symptoms in multiple languages, and advice on what to do.
- **Scoring System**: In my `helpers.py` file, I wrote an algorithm that gives "points" based on what the user types.
    - If they mention a disease name, it gets 50 points.
    - If they mention a symptom like "green diarrhea," it gets more points.
    - If they say something scary like "my birds are dying," the system gives a huge boost to the most dangerous diseases so it can warn the user immediately.
- **Smart Matching**: The code is smart enough to tell the difference between symptoms. For example, if someone mentions "blood," it checks if they also mentioned "coughing" or "diarrhea" to figure out which disease it actually is.

### 3. Safety and Filters
I also added some "guardrails" to make sure the bot stays on topic. If a user asks about politics or the weather, the bot politely says it only knows about poultry health. I also made sure that for really bad diseases like Bird Flu, the bot adds a big warning at the start so the farmer knows to call the vet right away.

## The Files in My Project

Here is a breakdown of what I wrote for each part of the app:

- **`app.py`**: This is the main Flask server. It handles the web pages and the "chat" part where the user sends messages. I used Flask because it's lightweight and perfect for a project like this.
- **`helpers.py`**: I put all the heavy logic here. This is where the language detection and the disease-matching algorithm live. I kept it separate to make the code easier to read.
- **`knowledge_base.json`**: This is basically the database for the whole app. I spent a lot of time researching these diseases to make sure the symptoms and advice were correct.
- **`static/css/styles.css`**: I designed the look of the app here. I used an "Emerald and Gold" theme because green represents nature and gold feels like high-quality care. I made sure it looks good on phones since that's what most farmers use.
- **`static/js/script.js`**: This file handles the chat interface. I used JavaScript so that when you send a message, the page doesn't have to reload. It feels much more like a real chat app this way.
- **`templates/index.html`**: This is the HTML structure of the main page. I tried to keep it simple and clean so it’s easy to use.

## Why I Made Certain Choices

### JSON vs. SQL
I thought about using a SQL database, but I decided to use a **JSON file** instead. Since my database isn't huge, a JSON file is much faster and easier to move around. Also, for farmers with slow internet, a simple file lookup is faster than running a bunch of database queries.

### Vanilla JS and CSS
I didn't use any big libraries like React or Bootstrap. I wanted to keep the project as "light" as possible. By using just plain (vanilla) CSS and JavaScript, the app loads really fast even on old phones or slow 2G connections.

### Why not just use ChatGPT?
I decided to build my own retrieval system instead of using a generative AI like ChatGPT. I did this because I wanted to be 100% sure the advice was safe. Generative AI can sometimes give wrong medical dosages, but my app only gives advice that I have personally vetted and put in the JSON file.

### UX Design
I moved the chat input to the bottom of the screen, just like WhatsApp, because that's what most people are used to. I also made sure the bot’s messages and the user’s messages have different colors so the conversation is easy to follow.

## Challenges I Faced
The hardest part was definitely the language detection. At first, it would get confused if someone used a mix of English and Hausa. I had to tweak the "points" system for words to make sure it didn't switch languages by accident. Another challenge was getting the chat window to automatically scroll down when a new message appears—I eventually fixed this with a few lines of JavaScript.

## Future Work
For now, the app focuses on the two most common languages used by the farmers I’m targeting (English and Hausa). However, I see this as just the beginning. In the future, I plan to:
- **Add More Languages**: Expand support to Yoruba, Igbo, and Pidgin English to reach even more farmers across Nigeria.
- **Support Other Livestock**: Scale the knowledge base to include common diseases for goats, sheep, and cattle.
- **Offline Mode**: Develop a way for the app to work entirely offline, as internet access can be very unreliable in the field.

## AI Attribution
I used **Gemini** to help me organize the disease data and to find the right Hausa particles for the language detector. It also helped me debug a few issues with the Flask sessions and the CSS layout.
