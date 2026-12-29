// Opening a dashboard from the toolbar requires a click. Installation opens nothing.
chrome.action.onClicked.addListener(() => {
  chrome.tabs.create({ url: chrome.runtime.getURL('newtab.html') });
});
