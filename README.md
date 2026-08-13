# Review AI Analysis for Product Category

An AI-powered product review analysis platform built with **React, FastAPI, PostgreSQL, SQLAlchemy, and Google Gemini**.

The application allows users to submit product reviews and automatically analyzes them using AI to identify sentiment, sentiment score, summary, topics/categories, emotions, urgency, recommended actions, and confidence.

The platform also provides dashboard-level insights and an **Ask Agent** capability to answer questions based on review data stored in PostgreSQL.

---

## 🚀 Project Overview

Customer reviews contain valuable information about product quality, customer satisfaction, common complaints, and product improvement opportunities.

This project uses Generative AI to transform unstructured customer reviews into structured business insights.

### Review Analysis Flow

```text
User
  |
  v
React Frontend
  |
  | POST /api/v1/reviews
  v
FastAPI Backend
  |
  v
Review Service
  |
  +--------------------+
  |                    |
  v                    v
PostgreSQL         Google Gemini
  |                    |
  |                    v
  |              AI Review Analysis
  |                    |
  +---------<----------+
            |
            v
       Save Analysis
            |
            v
      API Response
            |
            v
      React Dashboard
