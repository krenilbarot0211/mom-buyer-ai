# Engineering Tradeoffs

## Overview

This document explains the design decisions made during development and the tradeoffs involved.

---

## 1) Static Data vs Live Data

Decision:

Use static dataset.

Reason:

- Faster development
- No API dependency
- No scraping required
- Predictable behavior

Tradeoff:

Data is not real-time.

---

## 2) Streamlit vs Web Framework

Decision:

Use Streamlit.

Reason:

- Fast UI development
- Minimal setup
- Suitable for prototype

Tradeoff:

Limited customization compared to full web frameworks.

---

## 3) RAG vs Machine Learning Model

Decision:

Use Retrieval-Augmented Generation.

Reason:

- Simple implementation
- No model training required
- Works well for structured data

Tradeoff:

Not as intelligent as trained models.

---

## 4) Local Processing vs Cloud Deployment

Decision:

Run locally.

Reason:

- Free
- No infrastructure required
- Easy testing

Tradeoff:

Not scalable for production.

---

## 5) Simple Logic vs Complex Algorithm

Decision:

Use rule-based comparison.

Reason:

- Easy to understand
- Reliable
- Fast

Tradeoff:

Less flexible than advanced AI models.

---

## Conclusion

The chosen architecture prioritizes:

- Simplicity
- Reliability
- Transparency
- Fast development

These tradeoffs are appropriate for a prototype system.
