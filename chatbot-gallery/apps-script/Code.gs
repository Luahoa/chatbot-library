/**
 * Code.gs - Backend logic for Google Apps Script
 */

// CONFIGURATION
const SHEET_NAME = "Sheet1"; // Change if your sheet name is different

/**
 * Serves the HTML page when a user visits the Web App URL.
 */
function doGet(e) {
  var template = HtmlService.createTemplateFromFile('index');
  
  // OPTIMIZATION: Fetch data on the server side before rendering (SSR).
  // This is faster and SEO-friendlier than fetching via AJAX.
  var data = getBotData();
  template.bots = data;
  
  return template.evaluate()
      .setTitle('Thư viện 100 Chatbots')
      .addMetaTag('viewport', 'width=device-width, initial-scale=1')
      .setXFrameOptionsMode(HtmlService.XFrameOptionsMode.ALLOWALL);
}

/**
 * Reads data from the active spreadsheet and transforms it into JSON.
 */
function getBotData() {
  try {
    var sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SHEET_NAME);
    if (!sheet) return [];
    
    var data = sheet.getDataRange().getValues();
    var headers = data[0]; 
    var rows = data.slice(1);
    
    var bots = rows.map(function(row) {
      var bot = {};
      // Map headers to row values dynamically
      headers.forEach(function(header, index) {
        bot[header] = row[index];
      });
      return bot;
    });
    
    // Filter active bots immediately
    return bots.filter(function(bot) {
      return bot.status === 'active';
    });
    
  } catch (e) {
    Logger.log("Error fetching data: " + e.toString());
    return [];
  }
}

/**
 * Optional: API endpoint if you want to use this as a pure JSON API 
 * for an external frontend (React/Next.js/Cloud Run).
 * Usage: https://script.google.com/.../exec?type=json
 */
function doGetAPI(e) {
  if (e.parameter.type === 'json') {
     var data = getBotData();
     return ContentService.createTextOutput(JSON.stringify(data))
       .setMimeType(ContentService.MimeType.JSON);
  }
  return doGet(e);
}
