function updateAstraUI() {
    const root = window.parent.document;
    const selectbox = root.querySelector('[data-testid="stSelectbox"]');
    const input = root.querySelector('[data-testid="stChatInput"]');
    
    if (selectbox && input) {
        selectbox.style.position = "absolute";
        selectbox.style.right = "100px";
        selectbox.style.bottom = "15px";
        selectbox.style.zIndex = "1000";
        selectbox.style.width = "130px";
        
        const inner = selectbox.querySelector('div[data-baseweb="select"]');
        if (inner) {
            inner.style.backgroundColor = "transparent";
            inner.style.border = "none";
            inner.style.color = "#ff4d4d";
            inner.style.fontWeight = "900";
        }
    }
}
setInterval(updateAstraUI, 500);