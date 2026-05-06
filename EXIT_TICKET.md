# Exit Ticket — Multi-Agent Research Lab

## 1. Case nào nên dùng multi-agent? Vì sao?

**Nên dùng multi-agent khi:**

- **Query phức tạp cần nhiều bước xử lý riêng biệt**: Ví dụ research → analysis → writing. Mỗi bước có skill set khác nhau, tách ra giúp prompt rõ ràng hơn.

- **Cần traceability và verifiability**: Khi output phải audit được (healthcare, legal, finance), việc tách từng agent giúp trace từng bước, biết ai làm gì, dễ debug và explain.

- **Quality quan trọng hơn latency/cost**: Research reports, technical documentation, compliance documents — nơi độ chính xác và đầy đủ thông tin quan trọng hơn tốc độ.

- **Cần gather external information**: Khi phải search, fetch APIs, query databases — tách agent researcher giúp tập trung vào retrieval, còn writer tập trung vào synthesis.

**Ví dụ thực tế:**
- Medical diagnosis assistant (research symptoms → analyze → recommend)
- Legal document analysis (extract facts → analyze precedents → draft opinion)
- Technical report generation (gather data → analyze trends → write summary)

---

## 2. Case nào không nên dùng multi-agent? Vì sao?

**Không nên dùng multi-agent khi:**

- **Query đơn giản, trả lời nhanh**: Chatbot FAQ, simple Q&A — một LLM call đủ, không cần orchestration overhead.

- **Latency-sensitive applications**: Real-time chat, voice assistants, interactive UIs — user không chờ được 30s cho 4 agent chạy tuần tự.

- **Cost-constrained**: Startup MVP, high-volume low-margin use cases — multi-agent tốn 3-4× tokens, không justify được ROI.

- **Task không tách được rõ ràng**: Nếu phải "ép" task vào nhiều agent mà không có ranh giới rõ, sẽ tạo ra complexity không cần thiết, dễ lỗi hơn single-agent.

- **Không cần structured output**: Nếu chỉ cần "một đoạn text hay", không cần cite sources, không cần phân tích riêng → single-agent đủ.

**Ví dụ thực tế:**
- Customer support chatbot (trả lời ngay, không cần research)
- Text summarization đơn giản (đọc → tóm tắt, không cần phân tích sâu)
- Creative writing (story generation, poetry — không cần fact-checking)

---

## Kết luận

Multi-agent là **tool for complexity**, không phải silver bullet. Dùng khi:
- Task thực sự phức tạp
- Cần traceability
- Quality > speed/cost

Không dùng khi:
- Task đơn giản
- Cần real-time response
- Budget hạn chế

**Trade-off chính**: Quality & Traceability ↔ Latency & Cost
