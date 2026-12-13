// =========================================================================
// Srishti IT Education Team — Free Google Sheet Backend (2-Minute Setup)
// =========================================================================
// कैसे लगाएं:
// 1. Google Drive में एक नया Google Sheet बनाएं (नाम रखें: Srishti Team Members)
// 2. ऊपर मेन्यू में Extensions -> Apps Script खोलें
// 3. वहां मौजूद सारा कोड हटाकर यह पूरा कोड पेस्ट करें और Save करें
// 4. Deploy -> New deployment -> Type: Web app
//    - Execute as: Me
//    - Who has access: Anyone
//    -> Deploy दबाएं और मिला हुआ Web App URL कॉपी करें
// 5. Srishti_IT_Education_Team_Card.html को Notepad में खोलें,
//    SHEET_URL = "" ढूंढें और "" के अंदर वह URL पेस्ट करके Save करें।
// बस! अब कोई भी स्टूडेंट घर से भी कार्ड बनाएगा तो सीधा आपकी Google Sheet में सेव होगा!
// =========================================================================

function doPost(e) {
  var ss = SpreadsheetApp.openById("16n8i1DfPVr92RmxAmyFWnmDqczn0cCNGwxZYbK8y3wo");
var sheet = ss.getSheets()[0];
  if (sheet.getLastRow() === 0) {
    sheet.appendRow([
      "Saved Time", "Member ID", "Student Name", "Gender",
      "Career Dream", "Skill Focus", "Batch", "Joined Date"
    ]);
  }
  var d = JSON.parse(e.postData.contents);
  sheet.appendRow([
    new Date(),
    d.id || "",
    d.name || "",
    d.gender || "",
    d.role || "",
    d.goal || "",
    d.batch || "",
    d.joined || ""
  ]);
  return ContentService
    .createTextOutput(JSON.stringify({ ok: true }))
    .setMimeType(ContentService.MimeType.JSON);
}
