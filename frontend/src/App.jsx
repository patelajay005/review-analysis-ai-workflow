import React from "react";
import { useEffect, useState } from "react";
import { getDashboard, getReviews, createReview, analyzeReview, askAgent } from "./api";

export default function App() {
  const [dashboard, setDashboard] = useState(null);
  const [reviews, setReviews] = useState([]);
  const [review, setReview] = useState({customer_name:"", product_name:"Laptop Pro X", rating:5, review_text:""});
  const [question, setQuestion] = useState("");
  const [agentAnswer, setAgentAnswer] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const load = async () => {
    try {
      const [d,r] = await Promise.all(
        [
            getDashboard(), 
            getReviews()
        ]);
      setDashboard(d); 
      setReviews(r);
    } catch(e)
    { 
        setError(e.message); 
    }
  };
  useEffect(() => { load(); }, []);

  const submitReview = async e => {
    e.preventDefault(); 
    setBusy(true); 
    setError("");
    try {
      await createReview({...review, rating:Number(review.rating)});
      setReview({...review, review_text:""}); await load();
    } catch(e) { setError(e.message); } finally { setBusy(false); }
  };

  const analyze = async id => {
    setBusy(true); setError("");
    try { await analyzeReview(id); await load(); }
    catch(e) { setError(e.message); } finally { setBusy(false); }
  };

  const chat = async e => {
    e.preventDefault(); setBusy(true); setError("");
    try { setAgentAnswer(await askAgent(question)); }
    catch(e) { setError(e.message); } finally { setBusy(false); }
  };

  return <div className="container">
    <header><h1>Review AI Platform</h1><p>FastAPI + PostgreSQL + Gemini + React</p></header>
    {error && <div className="error">{error}</div>}

    {dashboard && <section className="cards">
      <div><b>{dashboard.total_reviews}</b><span>Total Reviews</span></div>
      <div><b>{dashboard.average_rating}</b><span>Avg Rating</span></div>
      <div><b>{dashboard.positive}</b><span>Positive</span></div>
      <div><b>{dashboard.negative}</b><span>Negative</span></div>
    </section>}

    <div className="grid">
      <section className="panel"><h2>Add Review</h2>
        <form onSubmit={submitReview}>
          <input placeholder="Customer name" value={review.customer_name} onChange={e=>setReview({...review,customer_name:e.target.value})}/>
          <input placeholder="Product" value={review.product_name} onChange={e=>setReview({...review,product_name:e.target.value})}/>
          <select value={review.rating} onChange={e=>setReview({...review,rating:e.target.value})}>
            {[1,2,3,4,5].map(x=><option key={x} value={x}>{x} / 5</option>)}
          </select>
          <textarea placeholder="Write customer review..." value={review.review_text} onChange={e=>setReview({...review,review_text:e.target.value})}/>
          <button disabled={busy}>Save Review</button>
        </form>
      </section>

      <section className="panel"><h2>GenAI Agent</h2>
        <form onSubmit={chat}>
          <textarea placeholder="Example: What are the biggest customer complaints?" value={question} onChange={e=>setQuestion(e.target.value)}/>
          <button disabled={busy}>Ask Agent</button>
        </form>
        {agentAnswer && <div className="answer"><p>{agentAnswer.answer}</p><small>Tool: {agentAnswer.tool_used}</small></div>}
      </section>
    </div>

    <section className="panel"><h2>Reviews</h2>
      {reviews.map(r=><article className="review" key={r.id}>
        <div className="review-header"><strong>{r.product_name}</strong><span>{r.rating}/5</span></div>
        <p>{r.review_text}</p>
        {r.sentiment ? <div className="analysis">
          <b>{r.sentiment}</b> · {r.emotion} · urgency: {r.urgency}
          <p>{r.summary}</p><small>Topics: {r.topics.join(", ")}</small>
          <p><b>Action:</b> {r.recommended_action}</p>
        </div> : <button onClick={()=>analyze(r.id)} disabled={busy}>Analyze with Gemini</button>}
      </article>)}
    </section>
  </div>;
}
