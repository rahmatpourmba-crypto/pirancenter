p = r'C:\Users\Admin\Desktop\PiranCenter\styles.css'
with open(p, 'r', encoding='utf-8') as f:
    css = f.read()

# 1. Replace the old mobile top nav collapsing block that hid .btn-add-listing span
old_nav_collapse = """@media (max-width: 480px) {
  .btn-add-listing span {
    display: none;
  }
  .btn-add-listing {
    padding: 8px 12px;
  }
}"""

new_nav_collapse = """@media (max-width: 768px) {
  .btn-tg-nav span,
  .btn-admin-nav span,
  .btn-pay-nav span {
    display: none;
  }
  .btn-tg-nav,
  .btn-admin-nav,
  .btn-pay-nav {
    padding: 7px 9px;
    font-size: 0.85rem;
  }
  .brand-badge img {
    width: 36px !important;
    height: 36px !important;
    border-radius: 9px !important;
  }
  .brand-title h1 {
    font-size: 1.02rem;
  }
  .brand-title span {
    display: none;
  }
}

@media (max-width: 480px) {
  .nav-actions {
    gap: 5px;
  }
  .btn-add-listing {
    padding: 7px 10px;
    font-size: 0.76rem;
    gap: 4px;
  }
  .btn-add-listing span {
    display: inline;
  }
}"""

old_crlf = old_nav_collapse.replace('\n', '\r\n')
if old_nav_collapse in css:
    css = css.replace(old_nav_collapse, new_nav_collapse, 1)
elif old_crlf in css:
    css = css.replace(old_crlf, new_nav_collapse.replace('\n', '\r\n'), 1)
else:
    raise RuntimeError("old_nav_collapse not found!")

# 2. Append comprehensive mobile roominess & modal fit rules
mobile_polish = """

/* Mobile Roominess, Compact Typography & Modal Fit (Phones <= 600px) */
@media (max-width: 600px) {
  .header-wrapper {
    padding: 8px 10px;
  }
  .hero-section {
    margin: 12px auto 6px;
    padding: 0 10px;
  }
  .hero-tag {
    font-size: 0.72rem;
    padding: 4px 10px;
    margin-bottom: 8px;
  }
  .hero-headline {
    font-size: 1.18rem;
    line-height: 1.4;
    margin-bottom: 6px;
  }
  .hero-subtitle {
    font-size: 0.8rem;
    line-height: 1.5;
  }
  .master-tabs .tab-btn {
    padding: 8px 12px;
    font-size: 0.8rem;
  }
  .stats-banner {
    padding: 0 10px;
    margin: 12px auto;
  }
  .stats-grid {
    grid-template-columns: 1fr 1fr !important;
    gap: 8px !important;
  }
  .stat-item {
    padding: 10px !important;
    gap: 8px !important;
  }
  .stat-icon {
    font-size: 1.15rem !important;
  }
  .stat-info h4 {
    font-size: 0.95rem !important;
  }
  .stat-info p {
    font-size: 0.7rem !important;
    line-height: 1.3;
  }
  .cat-pill-btn {
    padding: 6px 11px;
    font-size: 0.76rem;
    gap: 5px;
  }
  .cat-emoji {
    font-size: 0.95rem;
  }
  .tg-banner-box {
    margin: 16px auto;
    padding: 0 10px;
  }
  .tg-banner-card {
    padding: 14px;
    gap: 12px;
    border-radius: 14px;
  }
  .tg-qr-img {
    width: 82px;
    height: 82px;
  }
  .tg-banner-content {
    min-width: 0;
  }
  .tg-banner-content h3 {
    font-size: 0.98rem;
  }
  .tg-banner-content p {
    font-size: 0.78rem;
  }
  .btn-join-tg {
    padding: 9px 16px;
    font-size: 0.82rem;
    width: 100%;
    justify-content: center;
  }

  /* Roomy & Fully-Visible Add Listing + Payment Modals on Mobile */
  .modal-overlay {
    padding: 6px;
    align-items: flex-end;
  }
  .modal-box {
    border-radius: 16px 16px 12px 12px;
    max-height: 94vh;
    padding: 14px 14px 16px;
  }
  .modal-header {
    margin-bottom: 10px;
    padding-bottom: 8px;
  }
  .modal-header h3 {
    font-size: 0.95rem;
    line-height: 1.35;
  }
  .btn-close {
    width: 28px;
    height: 28px;
    font-size: 16px;
  }
  .modal-box .form-group {
    margin-bottom: 9px;
  }
  .modal-box .form-label {
    font-size: 0.74rem;
    margin-bottom: 4px;
  }
  .modal-box .input-field,
  .modal-box .select-field {
    padding: 8px 10px;
    font-size: 0.8rem;
    border-radius: 8px;
  }
  .modal-box form > div[style*="grid-template-columns"] {
    gap: 8px !important;
  }
  .modal-box label[for="newTrade"],
  .modal-box label[for="newUrgent"] {
    font-size: 0.76rem !important;
    line-height: 1.4;
  }
  .modal-box form > div[style*="margin-top: 24px"] {
    margin-top: 14px !important;
    gap: 8px !important;
  }
  .modal-box .btn-add-listing,
  .modal-box .btn-lang {
    padding: 9px 12px;
    font-size: 0.82rem;
  }
  .bank-card-visual {
    padding: 12px 14px;
    margin-bottom: 12px;
  }
  .bank-card-number {
    font-size: 1.05rem;
    letter-spacing: 1px;
    margin-bottom: 8px;
  }
  .plan-picker-grid {
    gap: 7px;
    margin-bottom: 10px;
  }
  .plan-card-option {
    padding: 8px 10px;
  }
  .plan-card-option h5 {
    font-size: 0.82rem;
  }
  .plan-card-option p {
    font-size: 0.72rem;
  }
}
"""

css = css + mobile_polish.replace('\n', '\r\n')
with open(p, 'w', encoding='utf-8') as f:
    f.write(css)

print("Successfully patched styles.css for roomy mobile & modal layout!")
