import streamlit as st
import barcode
from barcode.writer import ImageWriter
from io import BytesIO
from PIL import Image
import pandas as pd
import zipfile
import tempfile
import os

st.set_page_config(
    page_title="ISBN-13 Barcode Generator",
    page_icon="\U0001F4DA",
    layout="centered"
)

if "png_buffer" not in st.session_state:
    st.session_state.png_buffer = None
if "jpg_buffer" not in st.session_state:
    st.session_state.jpg_buffer = None
if "isbn" not in st.session_state:
    st.session_state.isbn = None

with st.sidebar:
    st.title("\U0001F4DA ISBN Barcode Maker")
    st.caption("by You \u2728")
    st.markdown("---")
    st.info("Generate barcodes from ISBN-13 numbers.\nDownload as PNG, JPG, SVG, or PDF.")
    st.markdown("Made with :blue[Streamlit] + :orange[Pillow] + :green[python-barcode]")

st.title("\U0001F522 Enter ISBN-13 to Generate Barcode")

with st.expander("\U0001F3A8 Barcode Style Options", expanded=False):
    module_width = st.slider("Module Width (bar thickness)", 0.1, 0.5, 0.2, step=0.05, key="module_width")
    module_height = st.slider("Module Height", 10, 100, 50, key="module_height")
    font_size = st.slider("Font Size", 6, 24, 10, key="font_size")
    write_text = st.checkbox("Show ISBN text below barcode", value=True, key="write_text")

writer_options = {
    "module_width": module_width,
    "module_height": module_height,
    "font_size": font_size,
    "write_text": write_text,
}

isbn = st.text_input("Type your 13-digit ISBN number here:", max_chars=13)
generate_button = st.button("\u2728 Generate Barcode")

if generate_button:
    if not isbn.isdigit() or len(isbn) != 13:
        st.error("\u274C ISBN must be a 13-digit number.")
    else:
        try:
            with st.spinner("Generating your barcode..."):
                BarcodeClass = barcode.get_barcode_class('isbn13')
                code = BarcodeClass(isbn, writer=ImageWriter())
                png_buffer = BytesIO()
                code.write(png_buffer, options=writer_options)
                png_buffer.seek(0)

                image = Image.open(png_buffer).convert("RGB")
                jpg_buffer = BytesIO()
                image.save(jpg_buffer, format="JPEG")
                jpg_buffer.seek(0)

                st.session_state.png_buffer = png_buffer
                st.session_state.jpg_buffer = jpg_buffer
                st.session_state.isbn = isbn

                st.success("\u2705 Barcode generated successfully!")

        except Exception as e:
            st.error(f"\u26A0\uFE0F Something went wrong: {e}")

if st.session_state.png_buffer:
    st.image(st.session_state.png_buffer, caption=f"\U0001F4D8 Barcode for ISBN: {st.session_state.isbn}", use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        st.download_button(
            label="\U0001F4E5 Download PNG",
            data=st.session_state.png_buffer,
            file_name=f"{st.session_state.isbn}_barcode.png",
            mime="image/png",
        )
    with col2:
        st.download_button(
            label="\U0001F4E5 Download JPG",
            data=st.session_state.jpg_buffer,
            file_name=f"{st.session_state.isbn}_barcode.jpg",
            mime="image/jpeg",
        )

    svg_buffer = BytesIO()
    code_svg = barcode.get_barcode_class('isbn13')(st.session_state.isbn)
    code_svg.write(svg_buffer)
    svg_buffer.seek(0)
    st.download_button(
        label="\U0001F58B\uFE0F Download SVG",
        data=svg_buffer,
        file_name=f"{st.session_state.isbn}_barcode.svg",
        mime="image/svg+xml"
    )

    st.session_state.png_buffer.seek(0)
    image = Image.open(st.session_state.png_buffer).convert("RGB")
    pdf_buffer = BytesIO()
    image.save(pdf_buffer, format="PDF")
    pdf_buffer.seek(0)
    st.download_button(
        label="\U0001F4C4 Download PDF",
        data=pdf_buffer,
        file_name=f"{st.session_state.isbn}_barcode.pdf",
        mime="application/pdf"
    )

    st.divider()

st.subheader("\U0001F4C2 Bulk Barcode Generator (CSV Upload)")
uploaded_file = st.file_uploader("Upload CSV file with a column named 'ISBN'", type=["csv"])

if uploaded_file:
    try:
        df = pd.read_csv(uploaded_file)
        if 'ISBN' not in df.columns:
            st.error("CSV must contain a column named 'ISBN'.")
        else:
            valid_isbns = df['ISBN'].astype(str).str.strip()
            valid_isbns = valid_isbns[valid_isbns.str.match(r'^\d{13}$')]

            if valid_isbns.empty:
                st.warning("No valid 13-digit ISBNs found.")
            else:
                st.success(f"\u2705 Found {len(valid_isbns)} valid ISBNs. Generating barcodes...")

                with st.spinner("Generating and zipping barcodes..."):
                    temp_dir = tempfile.mkdtemp()
                    for isbn in valid_isbns:
                        code = barcode.get_barcode_class('isbn13')(isbn, writer=ImageWriter())
                        filename = os.path.join(temp_dir, f"{isbn}.png")
                        code.save(filename, options=writer_options)

                    zip_buffer = BytesIO()
                    with zipfile.ZipFile(zip_buffer, "w") as zip_file:
                        for file_name in os.listdir(temp_dir):
                            full_path = os.path.join(temp_dir, file_name)
                            zip_file.write(full_path, arcname=file_name)

                    zip_buffer.seek(0)

                st.download_button(
                    label="\U0001F4E6 Download ZIP of All Barcodes",
                    data=zip_buffer,
                    file_name="bulk_barcodes.zip",
                    mime="application/zip"
                )
    except Exception as e:
        st.error(f"\u26A0\uFE0F Failed to process file: {e}")

with st.expander("\u2139\uFE0F What is an ISBN?"):
    st.write("""
    - ISBN stands for *International Standard Book Number*.
    - It's a unique 13-digit identifier for books.
    - This app creates a scannable barcode from your ISBN for printing, catalogs, and publishing.
    """)
