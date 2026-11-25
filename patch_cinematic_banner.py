p = r'C:\Users\Admin\Desktop\PiranCenter\styles.css'
with open(p, 'r', encoding='utf-8') as f:
    css = f.read()

old_banner_css = """.hero-banner-wrap {
  max-width: 1080px;
  margin: 0 auto 20px;
  border-radius: 18px;
  overflow: hidden;
  box-shadow: 0 12px 32px rgba(15, 23, 42, 0.16);
  border: 1px solid rgba(166, 38, 38, 0.2);
  background: #0F172A;
}

.hero-banner-img {
  width: 100%;
  height: auto;
  display: block;
  object-fit: cover;
}"""

new_banner_css = """.hero-banner-wrap {
  position: relative;
  max-width: 1080px;
  margin: 0 auto 20px;
  border-radius: 18px;
  overflow: hidden;
  box-shadow: 0 14px 38px rgba(15, 23, 42, 0.28), 0 0 24px rgba(166, 38, 38, 0.22);
  border: 1px solid rgba(255, 255, 255, 0.16);
  background: #0F172A;
  animation: cinematicAura 7s ease-in-out infinite alternate;
}

.hero-banner-wrap::before {
  content: "";
  position: absolute;
  inset: 0;
  z-index: 2;
  pointer-events: none;
  box-shadow: inset 0 0 42px rgba(0, 0, 0, 0.45);
  border-radius: inherit;
}

.hero-banner-wrap::after {
  content: "";
  position: absolute;
  top: -20%;
  left: -60%;
  width: 45%;
  height: 140%;
  z-index: 3;
  pointer-events: none;
  background: linear-gradient(
    115deg,
    transparent 0%,
    rgba(255, 215, 130, 0.08) 38%,
    rgba(255, 255, 255, 0.22) 50%,
    rgba(56, 189, 248, 0.12) 62%,
    transparent 100%
  );
  transform: skewX(-18deg);
  animation: cinematicSheen 5.5s ease-in-out infinite;
}

.hero-banner-img {
  width: 100%;
  height: auto;
  display: block;
  object-fit: cover;
  transform-origin: center center;
  will-change: transform;
  animation: cinematicKenBurns 14s ease-in-out infinite alternate;
}

@keyframes cinematicKenBurns {
  0% {
    transform: scale(1) translate3d(0, 0, 0);
  }
  50% {
    transform: scale(1.035) translate3d(0.8%, -0.4%, 0);
  }
  100% {
    transform: scale(1.055) translate3d(-0.9%, 0.4%, 0);
  }
}

@keyframes cinematicSheen {
  0% {
    left: -65%;
    opacity: 0;
  }
  15% {
    opacity: 1;
  }
  55% {
    left: 125%;
    opacity: 0.9;
  }
  100% {
    left: 125%;
    opacity: 0;
  }
}

@keyframes cinematicAura {
  0% {
    box-shadow: 0 14px 36px rgba(15, 23, 42, 0.3), 0 0 22px rgba(166, 38, 38, 0.26);
  }
  100% {
    box-shadow: 0 16px 42px rgba(15, 23, 42, 0.36), 0 0 30px rgba(56, 189, 248, 0.32);
  }
}"""

old_crlf = old_banner_css.replace('\n', '\r\n')
if old_banner_css in css:
    css = css.replace(old_banner_css, new_banner_css, 1)
elif old_crlf in css:
    css = css.replace(old_crlf, new_banner_css.replace('\n', '\r\n'), 1)
else:
    raise RuntimeError("old_banner_css not found in styles.css!")

with open(p, 'w', encoding='utf-8') as f:
    f.write(css)

print("Successfully patched styles.css with cinematic banner animations!")
