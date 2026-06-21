# CSS Customization Guide - Document Navigator

## Quick Color Changes

All colors are defined as CSS variables for easy customization. Find this section in `streamlit_app.py`:

```css
:root {
  --primary: #667eea; /* Main accent color */
  --primary-dark: #764ba2; /* Dark accent */
  --secondary: #8b5cf6; /* Secondary accent */
  --bg-dark: #0f172a; /* Main background */
  --bg-secondary: #1e293b; /* Card background */
  --bg-tertiary: #334155; /* Tertiary background */
  --text-primary: #f1f5f9; /* Main text */
  --text-secondary: #cbd5e1; /* Secondary text */
  --border-color: #475569; /* Borders */
  --success: #10b981; /* Green (high confidence) */
  --warning: #f59e0b; /* Orange (medium confidence) */
  --error: #ef4444; /* Red (low confidence) */
}
```

---

## 🎨 Popular Color Themes

### Dark Blue Theme (Current)

```css
--primary: #667eea;
--primary-dark: #764ba2;
--secondary: #8b5cf6;
--bg-dark: #0f172a;
--bg-secondary: #1e293b;
```

### Dark Green Theme

```css
--primary: #10b981;
--primary-dark: #059669;
--secondary: #34d399;
--bg-dark: #0f2818;
--bg-secondary: #1a3a2a;
```

### Dark Orange Theme

```css
--primary: #f59e0b;
--primary-dark: #d97706;
--secondary: #fbbf24;
--bg-dark: #1a1410;
--bg-secondary: #2a2218;
```

### Minimalist Black Theme

```css
--primary: #a0aec0;
--primary-dark: #718096;
--secondary: #cbd5e0;
--bg-dark: #1a202c;
--bg-secondary: #2d3748;
```

### Neon Cyberpunk Theme

```css
--primary: #00d9ff;
--primary-dark: #0099cc;
--secondary: #ff006e;
--bg-dark: #0a0e27;
--bg-secondary: #16213e;
```

---

## 📐 Easy Customizations

### Change Border Radius

```css
/* Current (modern rounded): 6-16px */

/* More rounded (softer) */
.input-section {
  border-radius: 20px !important;
}
.metric-card {
  border-radius: 16px !important;
}
.answer-container {
  border-radius: 16px !important;
}

/* Less rounded (sharper) */
.input-section {
  border-radius: 4px !important;
}
.metric-card {
  border-radius: 4px !important;
}
.answer-container {
  border-radius: 4px !important;
}
```

### Change Typography Size

```css
/* Larger titles */
.main-title {
  font-size: 3.2rem !important; /* Was 2.8rem */
}

/* Smaller subtitle */
.subtitle {
  font-size: 0.9rem !important; /* Was 1rem */
}

/* Larger section titles */
.section-title {
  font-size: 1.3rem !important; /* Was 1.1rem */
}
```

### Change Spacing

```css
/* Increase padding everywhere */
.answer-container {
  padding: 2.5rem !important; /* Was 1.75rem */
}

.metric-card {
  padding: 1.75rem !important; /* Was 1.25rem */
}

/* Increase gaps */
.metrics-grid {
  gap: 1.5rem !important; /* Was 1rem */
}
```

### Change Shadows

```css
/* Add more prominent shadows */
[data-testid="baseButton-primary"]:hover {
  box-shadow: 0 12px 24px rgba(102, 126, 234, 0.4) !important;
}

/* Remove shadows */
[data-testid="baseButton-primary"]:hover {
  box-shadow: none !important;
}
```

---

## 🔄 Transition Effects

### Make Everything Slower (More Elegant)

```css
[data-testid="baseButton-primary"] {
  transition: all 0.5s ease !important; /* Was 0.3s */
}

.metric-card {
  transition: all 0.4s ease !important; /* Was 0.2s */
}
```

### Instant (No Animation)

```css
[data-testid="baseButton-primary"] {
  transition: none !important;
}

.metric-card {
  transition: none !important;
}
```

---

## 💡 Advanced CSS Tricks

### Glassmorphism Effect

```css
.answer-container {
  background: rgba(30, 41, 59, 0.5) !important;
  backdrop-filter: blur(10px) !important;
  border: 1px solid rgba(255, 255, 255, 0.1) !important;
}
```

### Gradient Text

```css
.main-title {
  background: linear-gradient(135deg, #ff006e 0%, #00d9ff 100%) !important;
  -webkit-background-clip: text !important;
  -webkit-text-fill-color: transparent !important;
  background-clip: text !important;
}
```

### Animated Gradient Border

```css
.answer-container {
  border-left: 4px solid transparent;
  background: linear-gradient(var(--bg-secondary), var(--bg-secondary)) padding-box;
  border-image: linear-gradient(135deg, var(--primary), var(--secondary)) 1 !important;
}
```

### Hover Glow Effect

```css
[data-testid="baseButton-primary"]:hover {
  box-shadow: 0 0 20px rgba(102, 126, 234, 0.6) !important;
}
```

---

## 🎯 Component-Specific Customizations

### Header Hero

```css
.header-hero {
  /* Change background */
  background: linear-gradient(
    135deg,
    rgba(16, 185, 129, 0.15) 0%,
    rgba(59, 130, 246, 0.15) 100%
  ) !important;

  /* Change border color */
  border: 1px solid rgba(16, 185, 129, 0.2) !important;

  /* Add padding */
  padding: 3rem 1rem !important;
}
```

### Input Section

```css
.input-section {
  /* Thicker border */
  border: 2px solid var(--primary) !important;

  /* More padding */
  padding: 2rem !important;

  /* Add shadow */
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.1) !important;
}
```

### Answer Card

```css
.answer-container {
  /* Different left border color */
  border-left: 6px solid var(--secondary) !important;

  /* Add shadow */
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2) !important;

  /* Different background */
  background: rgba(102, 126, 234, 0.05) !important;
}
```

### Metric Cards

```css
.metric-card {
  /* Add gradient background */
  background: linear-gradient(
    135deg,
    var(--bg-secondary) 0%,
    rgba(102, 126, 234, 0.1) 100%
  ) !important;

  /* Make text larger */
  .metric-value {
    font-size: 2.2rem !important;
  }
}
```

### Citation Badges

```css
.citation-badge {
  /* Change to solid background */
  background: var(--primary) !important;
  color: white !important;

  /* Add shadow on hover */
  &:hover {
    box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3) !important;
  }
}
```

---

## 🚀 Advanced Layouts

### Wider Content (Remove Max-Width)

```css
[data-testid="stMainBlockContainer"] {
  max-width: 100% !important;
  padding: 2rem 2rem !important; /* Increase horizontal padding */
}
```

### Centered Content

```css
[data-testid="stMainBlockContainer"] {
  max-width: 900px !important; /* Narrower for centered feel */
}
```

### Sidebar Collapse

```css
[data-testid="stSidebar"] {
  /* Hide sidebar on mobile */
  @media (max-width: 768px) {
    display: none !important;
  }
}
```

---

## 🎬 Dark/Light Mode Toggle

The app automatically uses Streamlit's theme, but you can force light mode:

```python
# Add this in streamlit_app.py after imports
import streamlit as st

# Force light theme (optional)
st.markdown("""
<style>
    /* This overrides to light theme - comment out for dark */
    :root {
        --bg-dark: #ffffff !important;
        --bg-secondary: #f8f9fa !important;
        --text-primary: #1e293b !important;
        --text-secondary: #64748b !important;
    }
</style>
""", unsafe_allow_html=True)
```

---

## 📝 Customization Workflow

1. **Identify** the element you want to change
2. **Find** the CSS class in the style block
3. **Modify** the properties
4. **Test** by running the app
5. **Adjust** as needed
6. **Save** your changes

---

## 🎨 Color Picker Tools

Generate gradients and colors:

- **Coolors.co** - Color palette generator
- **Tailwindcss.com** - Pre-made color palette
- **Webgradients.com** - Gradient library
- **Colourlovers.com** - Community colors

---

## 💾 Backup CSS

If you want to keep the original, save this section before editing:

```css
/* Original CSS variables backup */
:root {
  --primary: #667eea;
  --primary-dark: #764ba2;
  --secondary: #8b5cf6;
  --bg-dark: #0f172a;
  --bg-secondary: #1e293b;
  --bg-tertiary: #334155;
  --text-primary: #f1f5f9;
  --text-secondary: #cbd5e1;
  --border-color: #475569;
  --success: #10b981;
  --warning: #f59e0b;
  --error: #ef4444;
}
```

---

## 🆘 Troubleshooting CSS

### Changes Not Taking Effect

1. Clear Streamlit cache: `streamlit cache clear`
2. Refresh browser (Ctrl+F5 / Cmd+Shift+R)
3. Make sure syntax is correct (check for missing semicolons)
4. Check browser console for CSS errors

### Colors Not Showing

1. Verify hex codes are correct
2. Check selector matches element
3. Use `!important` flag if needed
4. Test in different browser

### Layout Broken

1. Review padding/margin changes
2. Check max-width values
3. Verify flexbox/grid properties
4. Test on different screen sizes

---

## 🎓 Learning Resources

- **MDN CSS**: https://developer.mozilla.org/en-US/docs/Web/CSS
- **CSS Tricks**: https://css-tricks.com
- **Tailwind CSS**: https://tailwindcss.com (for color inspiration)
- **Streamlit Docs**: https://docs.streamlit.io

---

**Have fun customizing! Your UI is now fully customizable! 🎨**
