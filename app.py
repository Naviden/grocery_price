import streamlit as st
# import database
# import ocr_engine

st.set_page_config(page_title="Grocery Price Monitor", layout="wide")

st.title("Grocery Price Monitor 🛒")

st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Upload Receipt", "Search Products"])

if page == "Upload Receipt":
    st.header("Upload Receipt 🧾")
    
    uploaded_file = st.file_uploader("Choose a receipt image", type=["jpg", "jpeg", "png"])
    
    if uploaded_file is not None:
        # Display the image
        image_bytes = uploaded_file.read()
        st.image(image_bytes, caption="Uploaded Receipt", width=300)
        
        if st.button("Process Receipt"):
            with st.spinner("Extracting text..."):
                try:
                    import ocr_engine
                    text = ocr_engine.extract_text(image_bytes)
                    st.subheader("Raw OCR Text")
                    st.text(text)
                    
                    parsed_data = ocr_engine.parse_receipt(text)
                    st.subheader("Parsed Data")
                    st.json(parsed_data)
                    
                    # Save to database
                    import database
                    import hashlib
                    
                    # Create a simple hash of the image to prevent duplicates
                    image_hash = hashlib.md5(image_bytes).hexdigest()
                    
                    if st.button("Save to Database"):
                        success, message = database.save_receipt(
                            parsed_data['supermarket'],
                            parsed_data['date'],
                            text,
                            parsed_data['items'],
                            image_hash
                        )
                        if success:
                            st.success(message)
                        else:
                            st.error(f"Failed to save: {message}")
                    
                except Exception as e:
                    st.error(f"Error processing receipt: {e}")

elif page == "Search Products":
    st.header("Search Products 🔍")
    
    query = st.text_input("Enter product name (e.g., 'Latte')")
    
    if query:
        import database
        results = database.find_cheapest(query)
        
        if results:
            st.subheader(f"Found {len(results)} results for '{query}'")
            
            # Display cheapest option prominently
            cheapest = results[0]
            st.success(f"🏆 Cheapest: **{cheapest['price']}€** at **{cheapest['supermarket']}** ({cheapest['product']})")
            
            # Display all results in a table
            import pandas as pd
            df = pd.DataFrame(results)
            st.dataframe(df)
        else:
            st.warning("No products found.")
