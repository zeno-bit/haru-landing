# 하루 — Landing Site

[하루](https://github.com/zeno-bit/Haru) iOS · iPadOS · macOS 일기 앱의 마케팅 / Privacy Policy 사이트.

GitHub Pages로 호스팅: `https://zeno-bit.github.io/haru-landing/`

## 구조

- `index.html` — 랜딩 페이지 (한국어 정적 + 기능 소개 + 개인정보 callout)
- `i18n.js` — 13개 언어 문구. App Store Connect 스토어 설명문 기반, 브라우저 언어 자동 선택 / `?lang=ja`로 지정
- `logo-en.png` — 한국어 외 언어용 영문 로고(앱 AppIconEN과 동일 규칙)
- `images/devices-{ko,en}.jpg` — 히어로 기기 이미지(임시: 스토어 Mac 6번 컷 크롭)
- `privacy-policy.html` — 개인정보처리방침 (한 / 영)
- `style.css` — Apple-like 디자인, 다크모드 자동 적응
- `logo.png` — 앱 아이콘 (512×512)

## 로컬 미리보기

```bash
python3 -m http.server 8000
# http://localhost:8000
```

## 배포

main 브랜치에 push하면 GitHub Pages가 자동 배포 (Settings → Pages → Source: main / root).
