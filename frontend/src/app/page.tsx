'use client';

import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Upload, Briefcase, Award, CheckCircle, RefreshCw, BookOpen, Compass, Target, Sparkles } from 'lucide-react';

const Github = (props: React.SVGProps<SVGSVGElement>) => (
  <svg
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="2"
    strokeLinecap="round"
    strokeLinejoin="round"
    {...props}
  >
    <path d="M15 22v-4a4.8 4.8 0 0 0-1-3.5c3 0 6-2 6-5.5.08-1.25-.27-2.48-1-3.5.28-1.15.28-2.35 0-3.5 0 0-1 0-3 1.5-2.64-.5-5.36-.5-8 0C6 2 5 2 5 2c-.3 1.15-.3 2.35 0 3.5A5.403 5.403 0 0 0 4 9c0 3.5 3 5.5 6 5.5-.39.49-.68 1.05-.85 1.65-.17.6-.22 1.23-.15 1.85v4" />
    <path d="M9 18c-4.51 2-5-2-7-2" />
  </svg>
);

interface RoadmapWeek {
  week: number;
  topic: string;
  tasks: string[];
  resources: string[];
}

interface AnalysisResult {
  status: string;
  role_target: string;
  match_score: number;
  user_profile: {
    detected_skills: string[];
    github_username: string;
  };
  detailed_gap: {
    [category: string]: {
      total: number;
      matched: number;
      missing: string[];
    };
  };
  learning_roadmap: {
    weeks: RoadmapWeek[];
    project_idea: string;
  };
}

export default function StudentDashboard() {
  // Mount Lifecycle State Guard
  const [mounted, setMounted] = useState(false);

  // Form Input Tracking States
  const [file, setFile] = useState<File | null>(null);
  const [githubUser, setGithubUser] = useState('');
  const [targetRole, setTargetRole] = useState('');

  // Processing & Evaluation Payload States
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  const popularRoles = ["Full Stack Developer", "Data Scientist", "UI/UX Engineer", "Machine Learning"];

  // Execute client anchor flip once hydration safely completes
  useEffect(() => {
    setMounted(true);
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file || !githubUser || !targetRole) {
      setError("Please fill out all fields so we can build your roadmap!");
      return;
    }

    setLoading(true);
    setError(null);
    setResult(null);

    const formData = new FormData();
    formData.append('file', file);
    formData.append('github_username', githubUser);
    formData.append('target_role', targetRole);

    try {
      const response = await axios.post('http://127.0.0.1:8000/analyze-full-profile', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });

      if (response.data.status === 'success') {
        setResult(response.data);
      } else {
        setError(response.data.message || "Oops! We couldn't analyze your profile right now.");
      }
    } catch (err: any) {
      setError(err.response?.data?.message || "Could not connect to the career engine. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  // Render a clean structural background placeholder until the client mounts.
  // This completely layout-locks the DOM tree against extension property adjustments.
  if (!mounted) {
    return (
      <div className="min-h-screen bg-slate-950 flex items-center justify-center">
        <RefreshCw className="w-8 h-8 text-teal-500 animate-spin" />
      </div>
    );
  }

  return (
    <main className="min-h-screen bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-slate-900 via-[#0f172a] to-black text-slate-100 p-6 md:p-12 font-sans selection:bg-teal-500/30">
      <div className="max-w-5xl mx-auto space-y-12">

        {/* Friendly Welcome Header */}
        <header className="text-center space-y-4 pt-8">
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-teal-500/10 border border-teal-500/20 text-teal-400 text-sm font-medium mb-4">
            <Sparkles className="w-4 h-4" /> AI-Powered Career Mentor
          </div>
          <h1 className="text-4xl md:text-5xl font-extrabold tracking-tight text-white">
            Find Your Path in Tech
          </h1>
          <p className="text-slate-400 max-w-2xl mx-auto text-lg">
            Upload your resume and GitHub, tell us your dream job, and let our AI guide you with a personalized learning roadmap.
          </p>
        </header>

        {/* Input Form Area */}
        {!result && (
          <div className="bg-slate-800/40 backdrop-blur-xl border border-slate-700/50 rounded-2xl p-6 md:p-10 max-w-2xl mx-auto shadow-2xl transition-all">
            <form onSubmit={handleSubmit} className="space-y-8">

              {/* Target Role with Suggestions */}
              <div className="space-y-3">
                <label className="text-sm font-medium flex items-center gap-2 text-slate-200">
                  <Compass className="w-4 h-4 text-teal-400" /> What is your dream role?
                </label>
                <input
                  type="text"
                  placeholder="e.g., Software Engineer, Android Developer..."
                  value={targetRole}
                  onChange={(e) => setTargetRole(e.target.value)}
                  className="w-full bg-slate-900/50 border border-slate-700 rounded-xl px-4 py-3.5 text-slate-100 placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-teal-500/50 focus:border-teal-500 transition-all"
                />
                <div className="flex flex-wrap gap-2 pt-2">
                  <span className="text-xs text-slate-500 py-1">Popular:</span>
                  {popularRoles.map((role) => (
                    <button
                      key={role}
                      type="button"
                      onClick={() => setTargetRole(role)}
                      className="text-xs px-3 py-1 bg-slate-800 hover:bg-slate-700 border border-slate-700 rounded-full text-slate-300 transition-colors"
                    >
                      {role}
                    </button>
                  ))}
                </div>
              </div>

              {/* GitHub Input */}
              <div className="space-y-3">
                <label className="text-sm font-medium flex items-center gap-2 text-slate-200">
                  <Github className="w-4 h-4 text-teal-400" /> GitHub Username
                </label>
                <input
                  type="text"
                  placeholder="e.g., your-github-handle"
                  value={githubUser}
                  onChange={(e) => setGithubUser(e.target.value)}
                  className="w-full bg-slate-900/50 border border-slate-700 rounded-xl px-4 py-3.5 text-slate-100 placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-teal-500/50 focus:border-teal-500 transition-all"
                />
              </div>

              {/* Friendly Resume Upload */}
              <div className="space-y-3">
                <label className="text-sm font-medium flex items-center gap-2 text-slate-200">
                  <Upload className="w-4 h-4 text-teal-400" /> Upload Resume (PDF)
                </label>
                <div className="relative group border-2 border-dashed border-slate-700 hover:border-teal-500/50 rounded-xl p-8 text-center cursor-pointer transition-all bg-slate-900/30 hover:bg-slate-900/50">
                  <input
                    type="file"
                    accept=".pdf"
                    onChange={(e) => setFile(e.target.files ? e.target.files[0] : null)}
                    className="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-10"
                  />
                  <div className="flex flex-col items-center gap-3">
                    <div className="p-3 bg-slate-800 rounded-full group-hover:scale-110 group-hover:text-teal-400 transition-all duration-300">
                      <Upload className="w-6 h-6 text-slate-400 group-hover:text-teal-400" />
                    </div>
                    {file ? (
                      <p className="text-sm text-teal-400 font-medium">{file.name}</p>
                    ) : (
                      <div className="space-y-1">
                        <p className="text-sm text-slate-300 font-medium">Click to browse or drag and drop</p>
                        <p className="text-xs text-slate-500">PDF documents only</p>
                      </div>
                    )}
                  </div>
                </div>
              </div>

              {error && <div className="text-sm text-rose-300 font-medium bg-rose-500/10 border border-rose-500/20 p-4 rounded-xl flex items-center gap-2"><span>⚠️</span> {error}</div>}

              {/* Warm Action Button */}
              <button
                type="submit"
                disabled={loading}
                className="w-full bg-teal-500 hover:bg-teal-400 disabled:bg-slate-700 text-slate-950 disabled:text-slate-500 font-bold py-4 px-4 rounded-xl transition-all shadow-[0_0_20px_rgba(20,184,166,0.3)] hover:shadow-[0_0_30px_rgba(20,184,166,0.5)] flex items-center justify-center gap-2 text-lg"
              >
                {loading ? (
                  <>
                    <RefreshCw className="w-5 h-5 animate-spin" />
                    <span>Mapping your journey...</span>
                  </>
                ) : (
                  <>
                    <Target className="w-5 h-5" />
                    <span>Discover My Path</span>
                  </>
                )}
              </button>
            </form>
          </div>
        )}

        {/* The Guided Dashboard */}
        {result && (
          <div className="space-y-8 animate-in fade-in slide-in-from-bottom-8 duration-700">

            {/* Encouraging Header */}
            <div className="text-center space-y-2 pb-4 border-b border-slate-800">
              <h2 className="text-2xl md:text-3xl font-bold text-white">Your Path to becoming a <span className="text-teal-400">{result.role_target}</span></h2>
              <p className="text-slate-400">Here is a clear, step-by-step breakdown of where you are and how to get there.</p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">

              {/* Softer Circular Progress */}
              <div className="bg-slate-800/40 backdrop-blur-md border border-slate-700/50 rounded-2xl p-8 flex flex-col items-center text-center justify-center relative overflow-hidden">
                <div className="absolute top-0 right-0 w-32 h-32 bg-teal-500/10 rounded-full blur-3xl"></div>
                <h3 className="text-sm font-medium text-slate-400 mb-6 flex items-center gap-2">
                  <Target className="w-4 h-4 text-teal-400" /> Current Readiness
                </h3>
                <div className="relative w-36 h-36 flex items-center justify-center">
                  <svg className="w-full h-full transform -rotate-90 drop-shadow-xl">
                    <circle cx="72" cy="72" r="60" strokeWidth="12" stroke="#1e293b" fill="transparent" />
                    <circle cx="72" cy="72" r="60" strokeWidth="12" stroke="#14b8a6" fill="transparent"
                      strokeDasharray={377}
                      strokeDashoffset={377 - (377 * result.match_score) / 100}
                      strokeLinecap="round"
                      className="transition-all duration-1000 ease-out"
                    />
                  </svg>
                  <div className="absolute flex flex-col items-center">
                    <span className="text-3xl font-black text-white">{result.match_score}%</span>
                    <span className="text-[10px] text-teal-400 font-bold uppercase tracking-widest mt-1">Match</span>
                  </div>
                </div>
              </div>

              {/* Acknowledging their existing skills gently */}
              <div className="bg-slate-800/40 backdrop-blur-md border border-slate-700/50 rounded-2xl p-8 md:col-span-2 space-y-5">
                <div className="flex items-center justify-between border-b border-slate-700/50 pb-4">
                  <div className="flex items-center gap-2">
                    <Award className="w-5 h-5 text-emerald-400" />
                    <h3 className="font-semibold text-slate-200 text-lg">Skills You Already Have</h3>
                  </div>
                </div>
                <p className="text-sm text-slate-400">Great job! We found these core strengths across your resume and GitHub:</p>
                <div className="flex flex-wrap gap-2.5">
                  {result.user_profile.detected_skills.map((skill, i) => (
                    <span key={i} className="px-3.5 py-1.5 bg-slate-900/80 border border-slate-700 shadow-sm rounded-lg text-sm font-medium text-slate-200">
                      {skill}
                    </span>
                  ))}
                </div>
              </div>
            </div>

            {/* Clear, approachable skill gap visualizer */}
            <div className="bg-slate-800/40 backdrop-blur-md border border-slate-700/50 rounded-2xl p-8 space-y-8">
              <div className="flex items-center gap-2 border-b border-slate-700/50 pb-4">
                <CheckCircle className="w-5 h-5 text-amber-400" />
                <h3 className="font-semibold text-slate-200 text-lg">What to Learn Next</h3>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {Object.entries(result.detailed_gap).map(([category, data]) => (
                  <div key={category} className="bg-slate-900/50 border border-slate-800 rounded-xl p-5 space-y-4">
                    <div className="flex justify-between items-center text-sm mb-1">
                      <span className="font-medium text-slate-300">{category}</span>
                      <span className="text-xs text-slate-500">{data.matched} / {data.total} Skills</span>
                    </div>
                    <div className="w-full bg-slate-800 h-2.5 rounded-full overflow-hidden">
                      <div className="bg-teal-500 h-full rounded-full transition-all duration-1000" style={{ width: `${data.total > 0 ? (data.matched / data.total) * 100 : 0}%` }}></div>
                    </div>
                    {data.missing.length > 0 ? (
                      <div className="flex flex-wrap gap-2 pt-2">
                        {data.missing.map((sk) => (
                          <span key={sk} className="text-xs px-2.5 py-1 font-medium rounded-md bg-slate-800 text-slate-300 border border-slate-700">
                            + {sk}
                          </span>
                        ))}
                      </div>
                    ) : (
                      <p className="text-sm text-emerald-400 font-medium flex items-center gap-1.5 pt-2">
                        <CheckCircle className="w-4 h-4" /> You're fully prepared here!
                      </p>
                    )}
                  </div>
                ))}
              </div>
            </div>

            {/* The friendly learning timeline */}
            <div className="bg-slate-800/40 backdrop-blur-md border border-slate-700/50 rounded-2xl p-8 space-y-8">
              <div className="flex items-center justify-between border-b border-slate-700/50 pb-4">
                <div className="flex items-center gap-2">
                  <BookOpen className="w-5 h-5 text-blue-400" />
                  <h3 className="font-semibold text-slate-200 text-lg">Your 4-Week Action Plan</h3>
                </div>
                <button onClick={() => setResult(null)} className="text-sm text-slate-400 hover:text-teal-400 transition-colors flex items-center gap-1 font-medium">
                  ← Start Over
                </button>
              </div>

              <div className="bg-blue-500/10 border border-blue-500/20 rounded-xl p-6 space-y-3">
                <h4 className="text-sm font-semibold text-blue-400 tracking-wide">💡 Capstone Project Idea</h4>
                <p className="text-slate-300 text-sm leading-relaxed">{result.learning_roadmap.project_idea}</p>
              </div>

              <div className="space-y-8 relative border-l-2 border-slate-800 pl-6 ml-2 pt-4">
                {result.learning_roadmap.weeks.map((weekData, idx) => (
                  <div key={idx} className="relative space-y-4">
                    <span className="absolute -left-[31px] top-1 w-3.5 h-3.5 rounded-full bg-teal-400 shadow-[0_0_10px_rgba(20,184,166,0.6)]"></span>

                    <div>
                      <span className="text-xs font-bold text-slate-500 tracking-wider uppercase mb-1 block">Week {weekData.week}</span>
                      <h4 className="text-lg font-semibold text-slate-100">{weekData.topic}</h4>
                    </div>

                    <ul className="space-y-2.5 text-slate-300 text-sm leading-relaxed">
                      {weekData.tasks.map((task, tIdx) => (
                        <li key={tIdx} className="flex items-start gap-2.5">
                          <span className="text-teal-500 mt-0.5">•</span>
                          <span>{task}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                ))}
              </div>
            </div>

          </div>
        )}
      </div>
    </main>
  );
}