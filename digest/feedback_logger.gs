/**
 * Wintermute Digest: feedback logger (Google Apps Script web app).
 *
 * Paste into Extensions > Apps Script inside your own Google Sheet, replace
 * YOUR_SPREADSHEET_ID, then Deploy > New deployment > Web app
 * (Execute as: Me, Who has access: Anyone). Put the /exec URL in FEEDBACK_WEBHOOK_URL.
 *
 * Each thumbs-up/down link in the email calls this script, which appends a row to the
 * "feedback" sheet and redirects the reader to the article.
 * Sheet headers (row 1): timestamp, article_id, rating, source, category, title, source_bias_score, bucket
 */
function doGet(e) {
  var p = e.parameter;
  var sheet = SpreadsheetApp.openById("YOUR_SPREADSHEET_ID").getSheetByName("feedback");
  sheet.appendRow([
    new Date().toISOString(),
    p.id || "",
    p.rating || "",
    p.source || "",
    p.category || "",
    p.title || "",
    p.source_bias_score || "",
    p.bucket || ""
  ]);
  var url = p.url || "https://www.google.com";
  if (url.indexOf("http") !== 0) url = "https://www.google.com";
  return HtmlService.createHtmlOutput(
    '<html><head><meta http-equiv="refresh" content="0;url=' + encodeURI(url) + '"></head>' +
    '<body>Redirecting...</body></html>'
  );
}
