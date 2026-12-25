// Every word on screen. A word is [text, weight class, baseline y, font size, letter-spacing em].
// Classes: r3 light, r4 regular, r8/r9 black, script = glowing handwritten word. Words are listed in READING order;
// rtl:true lays them out right to left. Keep the number of words per line: each one has its own sound-synced entrance.
window.COPY = {
  rtl: false,
  s1: { small: [['You', 'r4', 314, 51.5, -.05], ['are', 'r4', 314, 51.5, -.05]], big: ['Growing', 'r8', 381, 74.5, -.03], squiggleTop: 220 },
  s2: [['Your', 'r3', 367, 35.6, -.055], ['profits', 'r3', 367, 35.6, -.055], ["aren't", 'r3', 367, 35.6, -.055]],
  s3: {
    line1: [['More', 'r4', 289.5, 39.4, -.055], ['customers', 'r4', 289.5, 39.4, -.055], ['mean', 'r4', 289.5, 39.4, -.055]], gap2: 9,
    line2: [{ word: ['more', 'r4', 344.5, 39.4, -.055], in: [127, 133.5], dx: 14, dy: 14, blur: 6 }, { word: ['tasks', 'script', 358.5, 84, -.03], in: [131, 138], dx: 14, dy: 10, blur: 9 }],
  },
  s4: { small: [['more', 'r3', 299, 36.5, -.055], ['operational', 'r3', 299, 36.5, -.055]], big: ['costs', 'r9', 396, 136, -.058] },
  priorities: ['High', 'Low', 'Medium', 'Urgent'],
  tasks: ['Update Spreadsheet', 'Reply to Client', 'Update CRM', 'GENERATE INVOICE', 'Generate Report', 'Chase Late Payment', 'Follow Up New Lead', 'Order More Stock', 'Schedule Meetings', 'Approve Payroll', 'Answer Support', 'Renew Licences', 'File Tax Return', 'Plan Next Sprint', 'Onboard New Hire'],
};
