import streamlit as st
import pandas as pd
import streamlit.components.v1 as components
from datetime import date
import io

st.set_page_config(page_title="Mobile Barcode Booking System", layout="wide")

# ---------------- LOGIN ---------------- #
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "records" not in st.session_state:
    st.session_state.records = []

# ---------- LOGIN PAGE ---------- #
if not st.session_state.logged_in:
    st.title("🔐 Login")

    password = st.text_input("Enter Password", type="password")

    if st.button("Open"):
        if password == "hello":
            st.session_state.logged_in = True
            st.success("Login Successful")
            st.rerun()
        else:
            st.error("Wrong Password")

# ---------- MAIN APP ---------- #
else:
    st.title("📦 Mobile Barcode Booking System")

    st.subheader("📷 Scan Barcode")

    barcode_html = """
<script src="https://cdnjs.cloudflare.com/ajax/libs/quagga/0.12.1/quagga.min.js"></script>

<div id="scanner" style="width:100%; height:300px;"></div>

<script>
Quagga.init({
    inputStream: {
        type : "LiveStream",
        target: document.querySelector('#scanner'),
        constraints: {
            facingMode: "environment",
            width: { ideal: 1280 },
            height: { ideal: 720 }
        }
    },
    locator: {
        patchSize: "large",
        halfSample: false
    },
    numOfWorkers: 4,
    frequency: 10,
    decoder: {
        readers: [
            "ean_reader",
            "ean_8_reader",
            "code_128_reader",
            "upc_reader"
        ]
    },
    locate: true
}, function(err) {
    if (!err) {
        Quagga.start();
    }
});

let detected = false;

Quagga.onDetected(function(result) {
    if (detected) return;

    const code = result.codeResult.code;
    detected = true;

    window.parent.postMessage(code, "*");
    Quagga.stop();
});
</script>
"""

    components.html(barcode_html, height=250)

    scanned_barcode = st.text_input("Scanned Barcode (auto or manual)")

    st.subheader("📝 Booking Details")

    company = st.text_input("Company Name")
    booking_date = st.date_input("Date of Booking", value=date.today())
    weight = st.number_input("Weight (kg)", min_value=0.0)
    price = st.number_input("Price", min_value=0.0)

    if st.button("Load"):
        if scanned_barcode and company:
            st.session_state.records.append({
                "Barcode": scanned_barcode,
                "Company": company,
                "Date": booking_date,
                "Weight": weight,
                "Price": price
            })
            st.success("Added Successfully")
        else:
            st.warning("Please scan barcode and fill required details")

    # ---------- TABLE DISPLAY ---------- #
    if st.session_state.records:
        st.subheader("📊 Current Batch Records")

        df = pd.DataFrame(st.session_state.records)
        st.dataframe(df, use_container_width=True)

        # ---------- EXPORT EXCEL ---------- #
        buffer = io.BytesIO()
        df.to_excel(buffer, index=False, engine="openpyxl")
        buffer.seek(0)

        st.download_button(
            label="📥 Export to Excel",
            data=buffer,
            file_name="barcode_bookings.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

        st.info("After download, refresh the page to start new batch.")