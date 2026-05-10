import { useState } from "react";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

export default function ResumeAIAssistantUI() {
  const [resume, setResume] = useState(null);
  const [jobDescription, setJobDescription] = useState("");
  const [loading, setLoading] = useState(false);
  const [questions, setQuestions] = useState("");
  const [uploadMessage, setUploadMessage] = useState("");

  const uploadResume = async () => {
    if (!resume) {
      alert("Please select a resume PDF");
      return;
    }

    const formData = new FormData();
    formData.append("file", resume);

    try {
      setLoading(true);

      const response = await fetch(
        `${API_BASE_URL}/upload-resume/`,
        {
          method: "POST",
          body: formData,
        }
      );

      const data = await response.json();

      setUploadMessage(data.message);
    } catch (error) {
      console.error(error);
      alert("Resume upload failed");
    } finally {
      setLoading(false);
    }
  };

  const generateQuestions = async () => {
    if (!jobDescription.trim()) {
      alert("Please enter a job description");
      return;
    }

    try {
      setLoading(true);

      const response = await fetch(
        `${API_BASE_URL}/generate-interview-questions/`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            job_description: jobDescription,
          }),
        }
      );

      const data = await response.json();

      setQuestions(data.generated_questions);
    } catch (error) {
      console.error(error);
      alert("Question generation failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-100 p-6 flex justify-center items-start">
      <div className="w-full max-w-5xl bg-white rounded-3xl shadow-xl p-8 space-y-8">
        <div>
          <h1 className="text-4xl font-bold">
            AI Resume Interview Assistant
          </h1>

          <p className="text-gray-500 mt-3 text-lg">
            Upload a resume and generate personalized interview questions based
            on the job description.
          </p>
        </div>

        <div className="grid md:grid-cols-2 gap-8">
          <div className="space-y-6">
            <div className="bg-gray-50 border border-gray-200 rounded-2xl p-6">
              <h2 className="text-xl font-semibold mb-4">Upload Resume</h2>

              <input
                type="file"
                accept="application/pdf"
                onChange={(e) => setResume(e.target.files[0])}
                className="block w-full mb-4"
              />

              <button
                onClick={uploadResume}
                disabled={loading}
                className="w-full bg-black text-white py-3 rounded-2xl hover:opacity-90 transition"
              >
                {loading ? "Uploading..." : "Upload Resume"}
              </button>

              {uploadMessage && (
                <p className="mt-4 text-sm text-green-600">
                  {uploadMessage}
                </p>
              )}
            </div>

            <div className="bg-gray-50 border border-gray-200 rounded-2xl p-6">
              <h2 className="text-xl font-semibold mb-4">
                Job Description
              </h2>

              <textarea
                rows={10}
                value={jobDescription}
                onChange={(e) => setJobDescription(e.target.value)}
                placeholder="Paste the job description here..."
                className="w-full border border-gray-300 rounded-2xl p-4 outline-none focus:ring-2 focus:ring-black resize-none"
              />

              <button
                onClick={generateQuestions}
                disabled={loading}
                className="w-full mt-4 bg-black text-white py-3 rounded-2xl hover:opacity-90 transition"
              >
                {loading
                  ? "Generating Questions..."
                  : "Generate Interview Questions"}
              </button>
            </div>
          </div>

          <div className="bg-gray-50 border border-gray-200 rounded-2xl p-6 overflow-auto">
            <h2 className="text-xl font-semibold mb-4">
              AI Generated Questions
            </h2>

            {questions ? (
              <div className="whitespace-pre-wrap leading-8 text-gray-700">
                {questions}
              </div>
            ) : (
              <p className="text-gray-400">
                Generated interview questions will appear here.
              </p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
