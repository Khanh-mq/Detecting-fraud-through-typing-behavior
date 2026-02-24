import streamlit as st
import requests
import json

# Target string
target = "maiquockhanh"

# Giao diện
st.title("Nhận diện hành vi gõ phím")
st.write(f"**Chuỗi mục tiêu:** {target}")

# JavaScript để bắt sự kiện phím
js = f"""
<script>
const target = "{target}";
let typedString = "";
let pressTimes = {{}};
let releaseTimes = {{}};

document.addEventListener('keydown', (e) => {{
    const key = e.key;
    const index = typedString.length;

    if (index >= target.length) return;

    if (key !== target[index]) {{
        alert("Sai ký tự! Vui lòng gõ lại từ đầu.");
        typedString = "";
        pressTimes = {{}};
        releaseTimes = {{}};
        return;
    }}

    pressTimes[index] = Date.now();
    typedString += key;
}});

document.addEventListener('keyup', (e) => {{
    const index = typedString.length - 1;

    if (index < 0) return;

    releaseTimes[index] = Date.now();

    if (typedString === target) {{
        const features = {{}};
        for (let i = 0; i < target.length; i++) {{
            features[`H.${{target[i]}}_${{i}}`] = (releaseTimes[i] - pressTimes[i]) / 1000;
            if (i < target.length - 1) {{
                features[`DD.${{target[i]}}_${{i}}.${{target[i+1]}}_${{i+1}}`] = 
                    (pressTimes[i+1] - pressTimes[i]) / 1000;
                features[`UD.${{target[i]}}_${{i}}.${{target[i+1]}}_${{i+1}}`] = 
                    (pressTimes[i+1] - releaseTimes[i]) / 1000;
            }}
        }}
        fetch('http://localhost:5000/predict', {{
            method: 'POST',
            headers: {{ 'Content-Type': 'application/json' }},
            body: JSON.stringify(features)
        }})
        .then(response => response.json())
        .then(data => {{
            parent.postMessage({{ type: 'RESULT', data: data }}, '*');
        }});
    }}
}});
</script>
"""

# Hiển thị component HTML
st.components.v1.html(js, height=0)

# Nhận kết quả từ JavaScript
result = st.experimental_get_query_params().get('result', [None])[0]

if result:
    result = json.loads(result)
    st.write("Kết quả dự đoán:", result['message'])

# Nút reset
if st.button("Reset"):
    st.experimental_set_query_params(result=None)