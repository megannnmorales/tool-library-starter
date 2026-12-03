const readStream = async () => {
  const started = Date.now();
  const response = await fetch("http://localhost:4000");
  if (!response.body) throw new Error("The response has no body to read.");

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let received = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    const text = decoder.decode(value, { stream: true });
    received += text;
    console.log(
      `${Date.now() - started}ms  +${JSON.stringify(text)}  (${value.length} bytes)`,
    );
  }

  console.log("Stream closed. Full text:", received);
};

try {
  await readStream();
} catch (err: unknown) {
  if (!(err instanceof Error)) throw err;
  console.log("Reading failed:", err.name, err.message);
}
