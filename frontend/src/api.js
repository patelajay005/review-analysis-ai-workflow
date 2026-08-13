const BASE_URL = "http://localhost:8000/api/v1";

async function request(path, options = {}) {
  const response = await fetch(`${BASE_URL}${path}`, {
    headers: {"Content-Type": "application/json", ...(options.headers || {})}, ...options
  });
  if (!response.ok) throw new Error(await response.text() || "Request failed");
  return response.json();
}
export const getDashboard = () => request("/reviews/dashboard");
export const getReviews = () => request("/reviews");
export const createReview = body => request("/reviews", {method:"POST", body:JSON.stringify(body)});
export const analyzeReview = id => request(`/reviews/${id}/analyze`, {method:"POST"});
export const askAgent = question => request("/agent/chat", {method:"POST", body:JSON.stringify({question})});
