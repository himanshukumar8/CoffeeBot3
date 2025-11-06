import os
import json
import re
import time
import tempfile
import requests
import gradio as gr
import google.generativeai as genai

# =======================
# ✅ GEMINI SETUP
# =======================
api_key = os.environ.get("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("GOOGLE_API_KEY not found. Set it using: setx GOOGLE_API_KEY \"your_key\" (Windows) or export GOOGLE_API_KEY=... (mac/linux)")

genai.configure(api_key=api_key)
model = genai.GenerativeModel("models/gemini-2.5-flash")

# =======================
# ✅ MENU LOAD
# =======================
with open("menu.json", "r", encoding="utf-8") as f:
    MENU = json.load(f)

CURRENCY = MENU.get("currency", "₹")
SECTIONS = MENU["sections"]

NAME_TO_ITEM = {}
ID_TO_ITEM = {}
for items in SECTIONS.values():
    for it in items:
        NAME_TO_ITEM[it["name"].lower()] = it
        ID_TO_ITEM[it["id"].lower()] = it

PLACEHOLDER_IMG = "https://cdn-icons-png.flaticon.com/512/924/924514.png"

def validate_image_url(url: str) -> str:
    try:
        if not url or not url.startswith("http"):
            return PLACEHOLDER_IMG
        res = requests.head(url, timeout=3)
        if res.status_code == 200:
            return url
    except Exception:
        pass
    return PLACEHOLDER_IMG

# =======================
# 🤝 SHARED CART (FILE-BASED)
# =======================
# =======================
# 🤝 SHARED CART (FILE-BASED)
# =======================
SHARED_CART_FILE = "shared_cart.json"

def _init_shared_cart():
    if not os.path.exists(SHARED_CART_FILE):
        _atomic_write_json(SHARED_CART_FILE, {})

def _atomic_write_json(path, data):
    # ✅ Write temp file in same folder as target (fix for Windows)
    tmp_fd, tmp_path = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(path)))
    try:
        with os.fdopen(tmp_fd, "w", encoding="utf-8") as tmp_file:
            json.dump(data, tmp_file, indent=2)
        os.replace(tmp_path, path)
    except Exception:
        try:
            os.unlink(tmp_path)
        except Exception:
            pass
        raise

        

def load_shared_cart():
    _init_shared_cart()
    try:
        with open(SHARED_CART_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def save_shared_cart(cart_dict):
    _atomic_write_json(SHARED_CART_FILE, cart_dict)

def update_cart_display():
    cart = load_shared_cart()
    if not cart:
        return "🛒 **Cart is empty.**"
    lines, total = ["### 🧾 Shared Cart"], 0
    for name, info in cart.items():
        qty, price = info["qty"], info["price"]
        total += qty * price
        lines.append(f"- {name} × {qty} — {CURRENCY}{price * qty}")
    lines.append(f"\n**Total:** {CURRENCY}{total}")
    return "\n".join(lines)

def add_to_cart(item_id_or_name):
    cart = load_shared_cart()
    key = str(item_id_or_name).strip().lower()
    item = ID_TO_ITEM.get(key) or NAME_TO_ITEM.get(key)
    if not item:
        return update_cart_display()
    name, price = item["name"], item["price"]
    cart[name] = cart.get(name, {"price": price, "qty": 0})
    cart[name]["qty"] += 1
    save_shared_cart(cart)
    return update_cart_display()

def add_qty(item_id_or_name, qty: int):
    cart = load_shared_cart()
    key = str(item_id_or_name).strip().lower()
    item = ID_TO_ITEM.get(key) or NAME_TO_ITEM.get(key)
    if item and qty > 0:
        name, price = item["name"], item["price"]
        cart[name] = cart.get(name, {"price": price, "qty": 0})
        cart[name]["qty"] += qty
        save_shared_cart(cart)
    return update_cart_display()

def clear_cart():
    save_shared_cart({})
    return update_cart_display()

def calculate_bill():
    cart = load_shared_cart()
    if not cart:
        return "🧾 **No items to bill!**"
    total, lines = 0, ["### 🧾 CoffeeBot Bill — AI Café"]
    for name, info in cart.items():
        qty, price = info["qty"], info["price"]
        subtotal = qty * price
        total += subtotal
        lines.append(f"- {name} × {qty} — {CURRENCY}{subtotal}")
    tax = total * 0.05
    grand_total = total + tax
    lines.append(f"\n**Subtotal:** {CURRENCY}{total:.2f}")
    lines.append(f"**Tax (5%):** {CURRENCY}{tax:.2f}")
    lines.append(f"**Total:** {CURRENCY}{grand_total:.2f}")
    lines.append("\nThank you for ordering together! ☕")
    return "\n".join(lines)

# =======================
# 🧠 CHAT (Phase 4B Agentic + Shared Cart)
# =======================
SYSTEM_JSON_GUIDE = """
You are CoffeeBot, an AI barista that converts user messages into actions.
Return ONLY a compact JSON object (no prose) with one of these shapes:

1) Add items:
{"action":"add","items":[{"id_or_name":"latte","qty":1},{"id_or_name":"mocha","qty":2}]}

2) Show cart:
{"action":"show_cart"}

3) Clear cart:
{"action":"clear_cart"}

4) Generate bill:
{"action":"bill"}

5) Recommend items:
{"action":"recommend","items":["Espresso","Mocha"]}

Rules:
- Use exact item names or ids from this menu:
"""

MENU_SUMMARY_FOR_LLM = {
    section: [
        {"id": it["id"], "name": it["name"], "price": it["price"]}
        for it in items
    ] for section, items in SECTIONS.items()
}

def extract_json(text: str):
    try:
        return json.loads(text)
    except Exception:
        pass
    m = re.search(r'\{[\s\S]*\}', text)
    if m:
        try:
            return json.loads(m.group(0))
        except Exception:
            return None
    return None

def handle_llm_action(intent: dict):
    if not intent or "action" not in intent:
        return "Sorry, I couldn't understand that. Could you rephrase?", None

    action = intent["action"]

    if action == "add":
        items = intent.get("items", [])
        added = []
        for it in items:
            key = str(it.get("id_or_name", "")).lower()
            qty = int(it.get("qty", 1))
            item = ID_TO_ITEM.get(key) or NAME_TO_ITEM.get(key)
            if item and qty > 0:
                add_qty(item["id"], qty)
                added.append(f"{item['name']} × {qty}")
        if added:
            return "Added: " + ", ".join(added) + " ☕", update_cart_display()
        return "Hmm, I couldn't match those items to our menu.", None

    if action == "show_cart":
        return "Here’s the shared cart:", update_cart_display()

    if action == "clear_cart":
        clear_cart()
        return "Shared cart cleared. 🧹", update_cart_display()

    if action == "bill":
        return calculate_bill(), None

    if action == "recommend":
        picks = [p for p in intent.get("items", []) if p.lower() in NAME_TO_ITEM]
        if picks:
            return "You might enjoy: " + ", ".join(picks) + " ☕", None
        return "How about a Latte or a Mocha today? ☕", None

    return "Not sure what to do with that request.", None

def chat_with_bot(history, message):
    intent_prompt = (
        SYSTEM_JSON_GUIDE
        + json.dumps(MENU_SUMMARY_FOR_LLM)
        + "\n\nUser message:\n"
        + message
        + "\n\nReturn ONLY the JSON object."
    )
    resp = model.generate_content(intent_prompt)
    intent = extract_json(resp.text or "")
    assistant_msg, _maybe_cart = handle_llm_action(intent)

    if assistant_msg not in ["Sorry, I couldn't understand that. Could you rephrase?", "Not sure what to do with that request."]:
        history.append({"role": "user", "content": message})
        history.append({"role": "assistant", "content": assistant_msg})
        return history, ""

    fallback_system = "You are CoffeeBot, a warm, concise café assistant (3–5 short sentences). Use light emojis."
    resp2 = model.generate_content(f"{fallback_system}\nUser: {message}\nCoffeeBot:")
    reply = (resp2.text or "I'm here to help!").strip()
    history.append({"role": "user", "content": message})
    history.append({"role": "assistant", "content": reply})
    return history, ""

# =======================
# 🎨 Minimal CSS (spacing only)
# =======================
custom_css = """
.gr-row { margin-top: 8px !important; margin-bottom: 12px !important; }
.gr-column { padding: 8px !important; }
.menu-card { background: #2b2b2b; border-radius: 10px; padding: 10px; text-align: center; }
"""

# =======================
# 🚀 GRADIO APP (with polling)
# =======================
with gr.Blocks(theme=gr.themes.Soft(), css=custom_css) as demo:
    gr.Markdown("# ☕ CoffeeBot 3.0 — Collaborative Ordering (Shared Cart)")

    # === Chat (agentic) ===
    with gr.Tab("💬 Chat"):
        chatbot = gr.Chatbot(type="messages", height=380)
        msg = gr.Textbox(
            placeholder="Try: buy latte, 2 cappuccinos, add muffin and mocha, show my cart, clear my order, generate bill, recommend something sweet…",
            show_label=False
        )
        msg.submit(chat_with_bot, [chatbot, msg], [chatbot, msg])
        gr.Button("Send").click(chat_with_bot, [chatbot, msg], [chatbot, msg])

    # === Order (shared) ===
    with gr.Tab("🛒 Order"):
        with gr.Row():
            cart_box = gr.Markdown(update_cart_display(), elem_id="cart_box")
        with gr.Row():
            clear_btn = gr.Button("🧹 Clear Shared Cart")
            bill_btn = gr.Button("🧾 Generate Bill")
            refresh_btn = gr.Button("🔄 Refresh")
        bill_out = gr.Markdown("")

        clear_btn.click(lambda: clear_cart(), None, cart_box)
        bill_btn.click(lambda: calculate_bill(), None, bill_out)
        refresh_btn.click(lambda: update_cart_display(), None, cart_box)

        # 4×2 grid per section
        for section_name, items in SECTIONS.items():
            gr.Markdown(f"## 🍽️ {section_name}")
            for i in range(0, len(items), 4):
                row_items = items[i:i+4]
                with gr.Row(equal_height=True):
                    for it in row_items:
                        img_url = validate_image_url(it.get("image", ""))
                        with gr.Column(scale=1, elem_classes=["menu-card"]):
                            gr.Image(value=img_url, show_label=False, height=150)
                            gr.Markdown(f"**{it['name']}**\n\n{CURRENCY}{it['price']}")
                            gr.Button(f"+ Add {it['name']}").click(
                                lambda item_id=it["id"]: add_to_cart(item_id),
                                None,
                                cart_box
                            )

        # 🔁 Auto-polling every 3s (keeps all users in sync)
        # We trigger a hidden textbox change with current timestamp -> refreshes cart_box
        refresh_ping = gr.Textbox(visible=False, elem_id="refresh_ping")
        refresh_ping.change(lambda _: update_cart_display(), inputs=refresh_ping, outputs=cart_box)

        gr.HTML("""
        <script>
        // Poll every 3s to refresh shared cart display
        setInterval(() => {
          const root = (window.gradioApp && window.gradioApp()) || document;
          const tb = root.querySelector('#refresh_ping textarea');
          if (tb) {
            tb.value = String(Date.now());
            tb.dispatchEvent(new Event('input', { bubbles: true }));
          }
        }, 3000);
        </script>
        """)

# =======================
# RUN
# =======================
if __name__ == "__main__":
    # Make sure the shared cart file exists
    _init_shared_cart()
    demo.launch(server_port=7860)
