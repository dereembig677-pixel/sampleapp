// Every word on screen. A word is [text, weight class, baseline y, font size, letter-spacing em].
// Classes: r3 light, r4 regular, r8/r9 black, script = glowing handwritten word. Words are listed in READING order;
// rtl:true lays them out right to left. Keep the number of words per line: each one has its own sound-synced entrance.
window.COPY = {
  rtl: true,
  s1: { small: [['تو', 'r4', 305, 50], ['داری', 'r4', 305, 50]], big: ['رشد می‌کنی', 'r8', 370, 68], squiggleTop: 211 },
  s2: [['ولی', 'r4', 363, 38], ['سودت', 'r4', 363, 38], ['نه', 'r4', 363, 38]],
  s3: {
    line1: [['مشتری', 'r4', 277, 39.4], ['بیشتر', 'r4', 277, 39.4], ['یعنی', 'r4', 277, 39.4]], gap2: 12,
    line2: [{ word: ['کار', 'script', 350, 88], in: [127, 134.5], dx: 14, dy: 10, blur: 9 }, { word: ['بیشتر', 'r4', 344, 39.4], in: [131.5, 138], dx: 14, dy: 14, blur: 6 }],
  },
  s4: { small: [['هزینهٔ', 'r3', 261, 40], ['عملیاتی', 'r3', 261, 40]], big: ['بیشتر', 'r9', 374, 122] },
  priorities: ['بالا', 'پایین', 'متوسط', 'فوری'], // high, low, medium, urgent
  tasks: ['به‌روزرسانی اکسل', 'جواب به مشتری', 'به‌روزرسانی CRM', 'صدور فاکتور', 'تهیهٔ گزارش', 'پیگیری بدهی‌ها', 'پیگیری مشتری جدید', 'سفارش کالا', 'هماهنگی جلسه‌ها', 'پرداخت حقوق‌ها', 'پاسخ پشتیبانی', 'تمدید مجوزها', 'اظهارنامهٔ مالیاتی', 'برنامهٔ هفتهٔ بعد', 'آموزش نیروی جدید'],
};
