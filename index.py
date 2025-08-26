import streamlit as st
from PIL import Image, ImageDraw, ImageFont, ImageColor
import io
import textwrap

st.set_page_config(page_title="🖼️ Texte sur image", layout="centered")
st.title("🖌️ Ajouter du texte sur une image avec padding")

uploaded_file = st.file_uploader("📤 Choisissez une image", type=["jpg", "jpeg", "png"])

if uploaded_file:
    image = Image.open(uploaded_file).convert("RGBA")

    # Inputs utilisateur
    text = st.text_area("✍️ Texte à ajouter", "Votre texte ici...")
    font_size = st.slider("🔠 Taille du texte", 20, 100, 40)
    text_color = st.color_picker("🎨 Couleur du texte", "#000000")
    background_color = st.color_picker("🟨 Couleur du fond du texte", "#FFFFFF")
    position_x = st.slider("↔️ Position X", 0, image.width)
    position_y = st.slider("↕️ Position Y", 0, image.height)

    # Création calque transparent
    txt_layer = Image.new("RGBA", image.size, (255, 255, 255, 0))
    draw = ImageDraw.Draw(txt_layer)

    try:
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        font = ImageFont.load_default()

    # Retour à la ligne automatique (ajustement largeur max possible)
    max_width = image.width - position_x - 20  # 20px marge à droite
    wrapped_text = textwrap.fill(text, width=40)  # Ajuster width si besoin

    lines = wrapped_text.split('\n')

    # Calcule taille de chaque ligne
    line_sizes = [draw.textbbox((0, 0), line, font=font) for line in lines]
    line_widths = [bbox[2] - bbox[0] for bbox in line_sizes]
    line_heights = [bbox[3] - bbox[1] for bbox in line_sizes]

    max_line_width = max(line_widths) if line_widths else 0
    total_text_height = sum(line_heights) + (len(lines) - 1) * 10  # 10px entre lignes

    padding = 15  # padding interne autour du texte

    # Calcul du rectangle de fond avec padding
    background_box = [
        position_x - padding,
        position_y - padding,
        position_x + max_line_width + padding,
        position_y + total_text_height + padding,
    ]

    # Dessiner le rectangle de fond avec transparence
    bg_rgba = ImageColor.getrgb(background_color) + (220,)
    draw.rectangle(background_box, fill=bg_rgba, outline=None)

    # Dessiner le texte avec padding (décalage)
    current_y = position_y
    for i, line in enumerate(lines):
        draw.text((position_x, current_y), line, font=font, fill=text_color)
        current_y += line_heights[i] + 10

    # Fusion image + texte
    combined = Image.alpha_composite(image, txt_layer)

    st.image(combined, caption="🖼️ Image modifiée", use_container_width=True)

    # Préparer le téléchargement
    output = io.BytesIO()
    combined.convert("RGB").save(output, format="PNG")
    img_data = output.getvalue()

    st.download_button(
        label="📥 Télécharger l'image modifiée",
        data=img_data,
        file_name="image_modifiee.png",
        mime="image/png"
    )
else:
    st.info("Veuillez téléverser une image pour commencer.")
