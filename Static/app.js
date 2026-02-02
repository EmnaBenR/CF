// Mock AI Hint Generator
function getAIHint(question) {
  if (!question) return "No question provided.";

  // very simple NLP-like logic
  const words = question.split(" ");
  const keywords = words.slice(0, Math.min(3, words.length));

  return "Think about: " + keywords.join(", ");
}

// Example usage (future hook)
function showHint() {
  const q = document.getElementById("question").value;
  alert(getAIHint(q));
}
