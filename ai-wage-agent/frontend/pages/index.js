javascript
import { useState } from "react";

export default function Home() {

  const [query, setQuery] = useState("");
  const [answer, setAnswer] = useState("");
  const [sources, setSources] = useState([]);

  const askQuestion = async () => {

    const response = await fetch("http://127.0.0.1:8000/chat", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ query })
    });

    const data = await response.json();

    setAnswer(data.answer);
    setSources(data.sources);
  };

  return (
    <div className="min-h-screen p-10 bg-gray-100">

      <h1 className="text-3xl font-bold mb-6">
        Worker Rights Assistant
      </h1>

      <textarea
        className="w-full border p-4 rounded"
        rows={4}
        placeholder="Ask your labour rights question..."
        value={query}
        onChange={(e) => setQuery(e.target.value)}
      />

      <button
        onClick={askQuestion}
        className="mt-4 bg-black text-white px-6 py-3 rounded"
      >
        Ask
      </button>

      <div className="mt-8 bg-white p-6 rounded shadow">
        <h2 className="text-xl font-bold mb-2">Answer</h2>
        <p>{answer}</p>
      </div>

      <div className="mt-8">
        <h2 className="text-xl font-bold mb-2">Sources</h2>

        {sources.map((source, index) => (
          <div
            key={index}
            className="bg-white p-4 rounded shadow mb-4"
          >
            <p><strong>{source.title}</strong></p>
            <p>Page: {source.page}</p>
          </div>
        ))}
      </div>
    </div>
  );
}