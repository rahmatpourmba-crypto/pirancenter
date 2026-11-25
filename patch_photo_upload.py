import os

base = r'C:\Users\Admin\Desktop\PiranCenter'

# 1. Patch index.html
index_path = os.path.join(base, 'index.html')
with open(index_path, 'r', encoding='utf-8') as f:
    html = f.read()

target_chk = '        <div class="form-group" style="display: flex; align-items: center; gap: 10px; margin-top: 6px;">'
photo_html = """        <div class="form-group" style="margin-top: 4px;">
          <label class="form-label">تصویر آگهی (اختیاری - گالری یا دوربین)</label>
          <div class="photo-upload-box">
            <input type="file" id="newImageFile" accept="image/*" style="display: none;" onchange="handleAdPhotoSelect(event)">
            <button type="button" class="btn-upload-photo" onclick="document.getElementById('newImageFile').click()">
              <i class="fas fa-camera"></i> انتخاب یا گرفتن عکس
            </button>
            <div id="newImagePreviewWrap" class="photo-preview-wrap" style="display: none;">
              <img id="newImagePreview" src="" alt="پیش‌نمایش عکس">
              <button type="button" class="btn-remove-photo" onclick="clearAdPhoto()" title="حذف عکس">&times;</button>
            </div>
          </div>
        </div>

        <div class="form-group" style="display: flex; align-items: center; gap: 10px; margin-top: 6px;">"""

assert target_chk in html, "target_chk not found in index.html"
if 'newImageFile' not in html:
    html = html.replace(target_chk, photo_html, 1)
    with open(index_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print("Patched index.html with photo upload input!")

# 2. Patch styles.css
css_path = os.path.join(base, 'styles.css')
with open(css_path, 'r', encoding='utf-8') as f:
    css = f.read()

photo_css = """

/* Compact Photo Upload in Add Listing Modal */
.photo-upload-box {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.btn-upload-photo {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: #F3F4F6;
  color: #1F2937;
  border: 1px dashed #9CA3AF;
  padding: 8px 12px;
  border-radius: 9px;
  font-size: 0.78rem;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-upload-photo:hover {
  background: #FFF5F5;
  border-color: var(--brand-red);
  color: var(--brand-red);
}

.photo-preview-wrap {
  position: relative;
  width: 52px;
  height: 52px;
  border-radius: 8px;
  overflow: hidden;
  border: 1px solid #D1D5DB;
}

.photo-preview-wrap img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.btn-remove-photo {
  position: absolute;
  top: 2px;
  right: 2px;
  width: 18px;
  height: 18px;
  border-radius: 50%;
  border: none;
  background: rgba(220, 38, 38, 0.9);
  color: #fff;
  font-size: 12px;
  line-height: 1;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
}
"""

if '.photo-upload-box' not in css:
    css = css + photo_css.replace('\n', '\r\n')
    with open(css_path, 'w', encoding='utf-8') as f:
        f.write(css)
    print("Patched styles.css with photo upload styles!")

# 3. Patch worker_d1_full.js injected script for client-side compression & image submission
worker_path = os.path.join(base, 'worker_d1_full.js')
with open(worker_path, 'r', encoding='utf-8') as f:
    w = f.read()

old_override = "// Override Add Listing with live D1 POST"
photo_js = r"""window._piranSelectedImageDataUrl = "";\n\nwindow.handleAdPhotoSelect = function(event) {\n  const file = event.target.files && event.target.files[0];\n  if (!file) return;\n  const reader = new FileReader();\n  reader.onload = function(e) {\n    const img = new Image();\n    img.onload = function() {\n      const maxDim = 640;\n      let w = img.width, h = img.height;\n      if (w > maxDim || h > maxDim) {\n        if (w > h) { h = Math.round(h * maxDim / w); w = maxDim; }\n        else { w = Math.round(w * maxDim / h); h = maxDim; }\n      }\n      const canvas = document.createElement('canvas');\n      canvas.width = w;\n      canvas.height = h;\n      const ctx = canvas.getContext('2d');\n      ctx.drawImage(img, 0, 0, w, h);\n      const compressed = canvas.toDataURL('image/jpeg', 0.72);\n      window._piranSelectedImageDataUrl = compressed;\n      const prev = document.getElementById('newImagePreview');\n      const wrap = document.getElementById('newImagePreviewWrap');\n      if (prev && wrap) {\n        prev.src = compressed;\n        wrap.style.display = 'block';\n      }\n    };\n    img.src = e.target.result;\n  };\n  reader.readAsDataURL(file);\n};\n\nwindow.clearAdPhoto = function() {\n  window._piranSelectedImageDataUrl = "";\n  const inp = document.getElementById('newImageFile');\n  if (inp) inp.value = "";\n  const wrap = document.getElementById('newImagePreviewWrap');\n  if (wrap) wrap.style.display = 'none';\n};\n\n// Override Add Listing with live D1 POST"""

old_img_line = r"""    image: listingType === 'property' \n      ? \"https://images.unsplash.com/photo-1600596542815-ffad4c1539a9?auto=format&fit=crop&w=800&q=80\"\n      : \"https://images.unsplash.com/photo-1542282088-72c9c27ed0cd?auto=format&fit=crop&w=800&q=80\","""

new_img_line = r"""    image: window._piranSelectedImageDataUrl || (listingType === 'property' \n      ? \"https://images.unsplash.com/photo-1600596542815-ffad4c1539a9?auto=format&fit=crop&w=800&q=80\"\n      : \"https://images.unsplash.com/photo-1542282088-72c9c27ed0cd?auto=format&fit=crop&w=800&q=80\"),"""

old_close = r"""  closeModal('addModal');\n  renderListings();"""
new_close = r"""  if (window.clearAdPhoto) window.clearAdPhoto();\n  closeModal('addModal');\n  renderListings();"""

assert old_override in w, "old_override not found"
assert old_img_line in w, "old_img_line not found"
assert old_close in w, "old_close not found"

if 'handleAdPhotoSelect' not in w:
    w = w.replace(old_override, photo_js, 1)
    w = w.replace(old_img_line, new_img_line, 1)
    w = w.replace(old_close, new_close, 1)
    with open(worker_path, 'w', encoding='utf-8') as f:
        f.write(w)
    print("Patched worker_d1_full.js with photo compression & upload!")
