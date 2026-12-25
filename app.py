from __future__ import annotations

import streamlit as st

from config.settings import settings
from src.main import build_orchestrator, build_rag_index
from src.services.catalog import load_products_csv


st.set_page_config(
    page_title="AutoCommerce | Smart product discovery",
    page_icon="🎧",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    :root {
        --ink: #18211f;
        --muted: #6c7772;
        --green: #196b50;
        --lime: #d4f36a;
        --line: #e7ebe7;
        --paper: #fbfcf8;
    }
    html, body, [class*="css"] { font-family: 'Segoe UI', sans-serif; }
    .stApp { background: var(--paper); color: var(--ink); }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stSidebar"] {
        background: #f2f5ed;
        border-right: 1px solid var(--line);
    }
    [data-testid="stSidebar"] > div { padding-top: 1.5rem; }
    h1, h2, h3 { font-family: 'Segoe UI', sans-serif; letter-spacing: -0.04em; }
    h1 { font-weight: 800; }
    .brand-mark {
        color: var(--green); font-family: 'Segoe UI', sans-serif;
        font-size: 1.05rem; font-weight: 800; letter-spacing: -0.04em;
    }
    .hero {
        padding: 2rem 2.2rem; border-radius: 22px;
        background: linear-gradient(115deg, #eaf4de 0%, #f5f6e9 55%, #edf5e9 100%);
        border: 1px solid #e2ead9; margin: 0.6rem 0 1.5rem;
    }
    .eyebrow {
        color: var(--green); font-size: .74rem; font-weight: 700;
        letter-spacing: .14em; text-transform: uppercase;
    }
    .hero h1 { font-size: clamp(2rem, 4vw, 3.1rem); line-height: 1.08; margin: .5rem 0; }
    .hero p { color: #54635c; font-size: 1rem; margin: .35rem 0 0; max-width: 670px; }
    .metric {
        border: 1px solid var(--line); border-radius: 15px; background: white;
        padding: 1rem 1.1rem; min-height: 88px;
    }
    .metric-label { color: var(--muted); font-size: .78rem; }
    .metric-value { color: var(--ink); font: 800 1.35rem 'Segoe UI', sans-serif; margin-top: .2rem; }
    .section-title {
        font: 800 1.35rem 'Segoe UI', sans-serif; letter-spacing: -.04em;
        margin: 1.2rem 0 .2rem;
    }
    .section-subtitle { color: var(--muted); font-size: .9rem; margin-bottom: 1rem; }
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: white; border-color: var(--line); border-radius: 16px;
    }
    .product-icon { font-size: 1.7rem; }
    .product-price { color: var(--green); font: 800 1.12rem 'Segoe UI', sans-serif; }
    .product-id { color: #8a948e; font-size: .72rem; }
    [data-testid="stChatMessage"] { background: white; border: 1px solid var(--line); }
    .stButton > button {
        border-radius: 999px; border-color: #dce5d9; background: white;
        color: var(--ink); font-weight: 600;
    }
    .stButton > button:hover { border-color: var(--green); color: var(--green); }
    [data-testid="stChatInput"] { border-color: #dce5d9; }
    footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def get_catalog():
    return load_products_csv(settings.raw_products_path)


@st.cache_resource
def get_assistant(offline: bool):
    retriever = build_rag_index(offline=offline)
    return build_orchestrator(retriever, offline=offline)


def render_product_cards(products, catalog):
    seen = set()
    cards = []
    for document in products:
        metadata = document.get("metadata", {})
        product_id = str(metadata.get("product_id", ""))
        if product_id and product_id not in seen:
            seen.add(product_id)
            row = catalog.loc[catalog["product_id"].astype(str) == product_id]
            if not row.empty:
                cards.append(row.iloc[0])

    if not cards:
        st.caption("No matching products were found in the catalog.")
        return

    for start in range(0, len(cards), 3):
        columns = st.columns(3, gap="medium")
        for column, product in zip(columns, cards[start : start + 3]):
            with column:
                with st.container(border=True):
                    st.markdown('<span class="product-icon">🎧</span>', unsafe_allow_html=True)
                    st.markdown(f"**{product['title']}**")
                    st.caption(f"{product['brand']}  ·  {product['category']}")
                    st.markdown(f'<div class="product-price">₹{product["price"]:,.0f}</div>', unsafe_allow_html=True)
                    st.write(product["description"])


catalog = get_catalog()
categories = sorted(catalog["category"].dropna().unique().tolist())
price_min = int(catalog["price"].min())
price_max = int(catalog["price"].max())

with st.sidebar:
    st.markdown('<div class="brand-mark">✳ AutoCommerce</div>', unsafe_allow_html=True)
    st.caption("Your AI-powered shopping companion")
    st.divider()
    st.markdown("### Explore the catalog")
    offline_mode = st.toggle(
        "Offline demo mode",
        value=True,
        help="Uses local search and template answers; no OpenAI API key is needed.",
    )
    selected_category = st.selectbox("Category", ["All categories", *categories])
    price_range = st.slider(
        "Maximum price",
        min_value=price_min,
        max_value=price_max,
        value=price_max,
        format="₹%d",
    )
    st.divider()
    st.markdown("### Try asking")
    suggestions = [
        "Recommend headphones under ₹3,000",
        "Which headphones have long battery life?",
        "How do returns and refunds work?",
    ]
    for index, suggestion in enumerate(suggestions):
        if st.button(suggestion, key=f"suggestion_{index}", use_container_width=True):
            st.session_state["pending_prompt"] = suggestion

assistant = get_assistant(offline_mode)

st.markdown(
    """
    <div class="hero">
      <div class="eyebrow">Discover something better</div>
      <h1>Find your next<br>favourite thing.</h1>
      <p>Tell our shopping assistant what you need. Get thoughtful recommendations
      grounded in the products in our catalog.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

metric_columns = st.columns(3)
metric_values = [
    ("Products", f"{len(catalog)}"),
    ("Categories", f"{catalog['category'].nunique()}"),
    ("Shopping help", "Always on"),
]
for column, (label, value) in zip(metric_columns, metric_values):
    with column:
        st.markdown(
            f'<div class="metric"><div class="metric-label">{label}</div>'
            f'<div class="metric-value">{value}</div></div>',
            unsafe_allow_html=True,
        )

st.markdown('<div class="section-title">Shop the catalog</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-subtitle">A handpicked selection, ready to explore.</div>',
    unsafe_allow_html=True,
)

filtered_catalog = catalog[catalog["price"] <= price_range]
if selected_category != "All categories":
    filtered_catalog = filtered_catalog[filtered_catalog["category"] == selected_category]

if filtered_catalog.empty:
    st.info("No products match these filters. Try increasing the maximum price.")
else:
    catalog_columns = st.columns(3, gap="medium")
    for index, (_, product) in enumerate(filtered_catalog.iterrows()):
        with catalog_columns[index % len(catalog_columns)]:
            with st.container(border=True):
                st.markdown('<span class="product-icon">🎧</span>', unsafe_allow_html=True)
                st.markdown(f"**{product['title']}**")
                st.caption(f"{product['brand']}  ·  {product['category']}")
                st.markdown(f'<div class="product-price">₹{product["price"]:,.0f}</div>', unsafe_allow_html=True)
                st.write(product["description"])

st.markdown('<div class="section-title">Ask the shopping assistant</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-subtitle">Product discovery, comparisons, and general store support.</div>',
    unsafe_allow_html=True,
)

if "messages" not in st.session_state:
    st.session_state["messages"] = []

for message in st.session_state["messages"]:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("products"):
            render_product_cards(message["products"], catalog)

typed_prompt = st.chat_input("Ask about a product, budget, or store policy...")
pending_prompt = st.session_state.pop("pending_prompt", None)
prompt = typed_prompt or pending_prompt

if prompt:
    st.session_state["messages"].append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Finding the right answer..."):
            result = assistant.run(prompt)
        st.markdown(result["final"])
        if result.get("products"):
            render_product_cards(result["products"], catalog)

    st.session_state["messages"].append(
        {
            "role": "assistant",
            "content": result["final"],
            "products": result.get("products", []),
        }
    )
