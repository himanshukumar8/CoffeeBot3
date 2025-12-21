# CoffeeBot 3.0 – Generative AI Café Assistant

CoffeeBot 3.0 is a conversational AI café assistant powered by Google's Gemini model.
It allows users to chat naturally, browse a live café menu, and place collaborative orders through both conversational and visual interfaces.

This project demonstrates an end-to-end Generative AI application integrating natural language understanding, dynamic UI rendering, and shared-state synchronization between multiple users.

Live Demo Link -  https://huggingface.co/spaces/Himanshu008/CoffeeBot
---

## Features

* **Conversational Ordering:** Users can interact with CoffeeBot via natural language to request, modify, or view items.
* **Menu Browsing:** Interactive 4×2 grid layout displaying café items with images, pricing, and quick-add functionality.
* **Shared Cart Collaboration:** Two or more users can access the same order session in real time, where actions are synchronized.
* **Smart Intent Recognition:** The AI detects commands like "buy a latte" and automatically updates the shared cart.
* **Bill Generation:** Orders are summarized with quantity, pricing, and total cost.
* **Deployed and Accessible:** Fully hosted on Hugging Face Spaces for public use.

---

## Tech Stack

| Layer                | Technology                                |
| -------------------- | ----------------------------------------- |
| **Frontend**         | Gradio                                    |
| **Backend / AI**     | Google Gemini API (`google-generativeai`) |
| **State Management** | JSON-based shared file system             |
| **Language**         | Python 3.x                                |
| **Deployment**       | Hugging Face Spaces                       |

---

## Project Structure

```
CoffeeBot3/
│
├── app.py                # Main application script
├── menu.json             # Menu configuration file
├── requirements.txt       # Python dependencies
├── README.md              # Project documentation
├── shared_cart.json       # Shared cart state file (auto-generated)
└── .gitignore             # Ignored directories and files
```

---

## Installation

1. **Clone the Repository**

   ```bash
   git clone https://github.com/<your-username>/CoffeeBot-3.0.git
   cd CoffeeBot-3.0
   ```

2. **Create a Virtual Environment**

   ```bash
   python -m venv venv
   venv\Scripts\activate       # Windows
   # or
   source venv/bin/activate    # macOS / Linux
   ```

3. **Install Dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Set Your Gemini API Key**

   ```bash
   setx GOOGLE_API_KEY "your_api_key_here"   # Windows
   export GOOGLE_API_KEY="your_api_key_here" # macOS / Linux
   ```

5. **Run the Application**

   ```bash
   python app.py
   ```

6. **Access the Web App**

   * Open your browser and navigate to:

     ```
     http://127.0.0.1:7860
     ```

---

## How It Works

1. The user interacts with the chatbot or selects items from the visual menu.
2. Natural language inputs are analyzed by Gemini, which can understand intents such as:

   * “Show me the menu.”
   * “Add one cappuccino.”
   * “Clear the cart.”
3. The backend updates a shared JSON-based cart file that maintains state across multiple user sessions.
4. Gradio dynamically updates the UI to reflect the changes in the shared cart.
5. The final bill is calculated automatically.

---

## Future Improvements

* Real-time synchronization using WebSocket or Firebase for multi-user updates.
* Integration with payment gateways (Stripe / Razorpay sandbox).
* Database-backed order management system.
* Analytics dashboard for tracking user interactions and sales.

---

## License

This project is released under the **MIT License**.
You are free to modify and distribute it with attribution.

---

## Author

**Himanshu Kumar**
Generative AI Developer | Machine Learning Engineer
GitHub: [https://github.com/<your-username>](https://github.com/<your-username>)
Project: CoffeeBot 3.0 – AI Café Assistant
