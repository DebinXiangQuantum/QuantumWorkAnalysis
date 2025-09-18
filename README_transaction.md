# Transaction Detail Page

This is a pixel-perfect HTML recreation of a mobile transaction detail screen with dimensions of 1080x2340 pixels.

## Features

- **Status Bar**: Displays time (11:21), system icons, and battery level (68%)
- **Header**: Shows "明细" (Details) with a back navigation arrow
- **Transaction Information**:
  - Payment amount: $695.00 USD
  - Transaction date: 2025/05/21
  - Credit card number: 5184 ****** 4177
  - Transaction description: CONFERENCE SERVICE INC.JPN
  - Posting date: 2025/05/22
- **Bottom Navigation**: Four navigation icons

## How to View

### Option 1: Using the Python Server
```bash
python3 server.py
```
Then open http://localhost:8000/transaction_detail.html in your browser.

### Option 2: Direct File Opening
Simply open `transaction_detail.html` directly in your web browser.

## Viewing Tips

For the best viewing experience:
1. Open your browser's developer tools (F12)
2. Toggle device emulation mode
3. Set custom dimensions to 1080x2340
4. Or set zoom to fit your screen while maintaining aspect ratio

## Technical Details

- Fixed dimensions: 1080x2340 pixels
- Responsive design disabled to maintain exact layout
- Chinese language support with appropriate fonts
- Clean, minimalist design following mobile UI patterns 