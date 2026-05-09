"use client";

import { useState } from "react";

type Source = {
  title?: string;
  page?: string | number;
};

export default function Home() {
  const [query, setQuery] = useState("");
  const [answer, setAnswer] = useState("");
  const [sources, setSources] = useState<Source[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");

  const askQuestion = async () => {
    if (!query.trim()) {
      return;
    }

    setIsLoading(true);
    setError("");
    setAnswer("");
    setSources([]);

    try {
      const response = await fetch("http://127.0.0.1:8000/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ query }),
      });

      if (!response.ok) {
        throw new Error(`Backend returned ${response.status}`);
      }

      const data = await response.json();

      setAnswer(data.answer || "No answer returned.");
      setSources(Array.isArray(data.sources) ? data.sources : []);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Could not connect to the backend."
      );
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <main className="min-h-screen bg-zinc-100 px-6 py-10 text-zinc-950">
      <section className="mx-auto flex w-full max-w-4xl flex-col gap-8">
        <div>
          <h1 className="text-3xl font-bold">Worker Rights Assistant</h1>
          <p className="mt-2 max-w-2xl text-zinc-600">
            Ask a labour rights question and get an answer grounded in the PDF
            documents processed by the backend.
          </p>
        </div>

        <div className="flex flex-col gap-4">
          <textarea
            className="min-h-32 w-full rounded-lg border border-zinc-300 bg-white p-4 text-base outline-none transition focus:border-zinc-900"
            placeholder="Ask your labour rights question..."
            value={query}
            onChange={(event) => setQuery(event.target.value)}
          />

          <button
            onClick={askQuestion}
            disabled={isLoading || !query.trim()}
            className="w-fit rounded-lg bg-zinc-950 px-6 py-3 font-medium text-white transition hover:bg-zinc-800 disabled:cursor-not-allowed disabled:bg-zinc-400"
          >
            {isLoading ? "Asking..." : "Ask"}
          </button>
        </div>

        {error ? (
          <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-red-700">
            {error}
          </div>
        ) : null}

        <section className="rounded-lg bg-white p-6 shadow-sm">
          <h2 className="text-xl font-semibold">Answer</h2>
          <p className="mt-3 whitespace-pre-wrap text-zinc-700">
            {answer || "Your answer will appear here."}
          </p>
        </section>

        <section>
          <h2 className="text-xl font-semibold">Sources</h2>

          <div className="mt-3 grid gap-3">
            {sources.length > 0 ? (
              sources.map((source, index) => (
                <div key={index} className="rounded-lg bg-white p-4 shadow-sm">
                  <p className="font-medium">{source.title || "Untitled"}</p>
                  <p className="mt-1 text-sm text-zinc-600">
                    Page: {source.page ?? "Unknown"}
                  </p>
                </div>
              ))
            ) : (
              <p className="text-zinc-600">No sources yet.</p>
            )}
          </div>
        </section>
      </section>
    </main>
  );
}
