import { Link } from 'react-router-dom';
import Button from '../components/Button';
import { useAuth } from '../hooks/useAuth';
import { Zap, Video, FileText, CheckCircle2, ArrowRight, Play, Star } from 'lucide-react';

/**
 * Home page component.
 * Redesigned for professional light mode aesthetic.
 */
const Home = () => {
    const { isAuthenticated } = useAuth();

    return (
        <div className="bg-[var(--bg-primary)] text-[var(--text-primary)] font-sans transition-colors duration-300">
            {/* Hero Section */}
            <section className="relative pt-20 pb-32 lg:pt-32 lg:pb-40 overflow-hidden bg-[var(--bg-primary)]">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center relative z-10">
                    <h1 className="text-5xl md:text-7xl font-black tracking-tight mb-8 text-[var(--text-primary)] leading-tight">
                        Turn Videos into <br />
                        <span className="text-transparent bg-clip-text bg-gradient-to-r from-blue-600 to-indigo-600 dark:from-blue-400 dark:to-indigo-400">
                            Professional Guides
                        </span>
                    </h1>

                    <p className="mt-6 text-xl text-[var(--text-secondary)] max-w-2xl mx-auto leading-relaxed">
                        Stop pausing and rewinding. Automatically convert any YouTube video into a structured, step-by-step PDF tutorial with screenshots and text descriptions in seconds.
                    </p>

                    <div className="mt-10 flex flex-col sm:flex-row gap-4 justify-center items-center">
                        {isAuthenticated ? (
                            <Link to="/dashboard">
                                <Button className="h-14 px-8 text-lg bg-blue-600 hover:bg-blue-700 text-white font-bold rounded-full shadow-xl shadow-blue-500/20 transition-all hover:scale-105">
                                    Go to Dashboard
                                    <ArrowRight className="ml-2 w-5 h-5" />
                                </Button>
                            </Link>
                        ) : (
                            <>
                                <Link to="/register">
                                    <Button className="h-14 px-8 text-lg bg-blue-600 hover:bg-blue-700 text-white font-bold rounded-full shadow-xl shadow-blue-500/20 transition-all hover:scale-105 border-0">
                                        Start for Free
                                        <ArrowRight className="ml-2 w-5 h-5" />
                                    </Button>
                                </Link>
                                <button onClick={() => document.getElementById('how-it-works')?.scrollIntoView({ behavior: 'smooth' })}>
                                    <Button variant="secondary" className="h-14 px-8 text-lg bg-[var(--bg-secondary)] text-[var(--text-primary)] border border-[var(--border-color)] hover:bg-[var(--bg-primary)] hover:border-[var(--text-secondary)] rounded-full transition-all font-semibold flex items-center gap-2">
                                        <Play className="w-5 h-5 fill-current" />
                                        See How It Works
                                    </Button>
                                </button>
                            </>
                        )}
                    </div>

                    <div className="mt-12 flex items-center justify-center gap-8 text-sm font-semibold text-[var(--text-secondary)]">
                        <div className="flex items-center gap-2"><CheckCircle2 className="w-5 h-5 text-green-500" /> No Credit Card Required</div>
                        <div className="flex items-center gap-2"><CheckCircle2 className="w-5 h-5 text-green-500" /> 10 Free Videos/Month</div>
                    </div>
                </div>

                {/* Decorative Background Elements */}
                <div className="absolute top-0 left-0 w-full h-full overflow-hidden pointer-events-none">
                    <div className="absolute top-[-10%] left-[-10%] w-[500px] h-[500px] bg-blue-400/10 dark:bg-blue-500/5 rounded-full blur-[100px]"></div>
                    <div className="absolute bottom-[-10%] right-[-10%] w-[500px] h-[500px] bg-indigo-400/10 dark:bg-indigo-500/5 rounded-full blur-[100px]"></div>
                </div>
            </section>

            {/* Trusted By Section (Placeholder) */}
            <section className="py-10 border-y border-[var(--border-color)] bg-gray-50/50 dark:bg-gray-800/50">
                <div className="max-w-7xl mx-auto px-4 text-center">
                    <p className="text-sm font-bold text-gray-400 dark:text-gray-500 uppercase tracking-widest mb-6">Trusted by content creators at</p>
                    <div className="flex flex-wrap justify-center gap-8 md:gap-16 opacity-50 grayscale hover:grayscale-0 transition-all duration-500">
                        {/* Placeholder Logos */}
                        {['Google', 'Microsoft', 'Notion', 'Spotify', 'Slack'].map(brand => (
                            <span key={brand} className="text-xl md:text-2xl font-black text-gray-400 dark:text-gray-500 select-none">{brand}</span>
                        ))}
                    </div>
                </div>
            </section>

            {/* Feature Highlights */}
            <section id="features" className="py-24 bg-[var(--bg-secondary)] relative">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                    <div className="text-center max-w-3xl mx-auto mb-20">
                        <h2 className="text-3xl md:text-4xl font-black text-[var(--text-primary)] mb-6">Everything you need to create professional documentation</h2>
                        <p className="text-xl text-[var(--text-secondary)]">Turn hours of video watching and screenshotting into a formatted guide in just minutes.</p>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-3 gap-12">
                        {[
                            {
                                icon: <Video className="w-8 h-8 text-blue-600 dark:text-blue-400" />,
                                title: "AI Transcription",
                                desc: "Our advanced AI converts speech to text with near-perfect accuracy, handling technical jargon and accents seamlessly."
                            },
                            {
                                icon: <Zap className="w-8 h-8 text-indigo-600 dark:text-indigo-400" />,
                                title: "Smart Frames",
                                desc: "Intelligent algorithms analyze video content to capture only the most relevant visual keyframes for your guide."
                            },
                            {
                                icon: <FileText className="w-8 h-8 text-violet-600 dark:text-violet-400" />,
                                title: "Instant PDF Export",
                                desc: "Download clean, professionally formatted PDFs ready to share with your team, students, or audience."
                            }
                        ].map((feature, idx) => (
                            <div key={idx} className="p-8 rounded-3xl bg-[var(--bg-primary)] border border-[var(--border-color)] hover:shadow-xl hover:shadow-blue-500/5 transition-all duration-300 group">
                                <div className="w-16 h-16 rounded-2xl bg-[var(--bg-secondary)] shadow-sm flex items-center justify-center mb-6 group-hover:scale-110 transition-transform duration-300">
                                    {feature.icon}
                                </div>
                                <h3 className="text-xl font-bold text-[var(--text-primary)] mb-3">{feature.title}</h3>
                                <p className="text-[var(--text-secondary)] leading-relaxed">{feature.desc}</p>
                            </div>
                        ))}
                    </div>
                </div>
            </section>

            {/* How It Works Section */}
            <section id="how-it-works" className="py-24 bg-[var(--bg-primary)] text-[var(--text-primary)] relative overflow-hidden">
                <div className="absolute inset-0 bg-[url('https://grainy-gradients.vercel.app/noise.svg')] opacity-10 mix-blend-soft-light"></div>

                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative z-10">
                    <div className="text-center mb-16">
                        <div className="inline-block px-3 py-1 rounded-full bg-blue-500/10 border border-blue-500/20 text-blue-600 dark:text-blue-300 font-bold text-sm mb-4">Simple Workflow</div>
                        <h2 className="text-3xl md:text-4xl font-black mb-6">From Video to Guide in 3 Steps</h2>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-3 gap-8 relative">
                        {/* Connecting Line (Desktop) */}
                        <div className="hidden md:block absolute top-12 left-[16%] right-[16%] h-0.5 bg-[var(--border-color)] z-0"></div>

                        {[
                            { step: "01", title: "Paste URL", desc: "Copy any YouTube video link and paste it into our converter." },
                            { step: "02", title: "AI Processing", desc: "Our engine analyzes the video, transcribes audio, and captures screenshots." },
                            { step: "03", title: "Download PDF", desc: "Get your fully formatted step-by-step guide instantly." }
                        ].map((item, idx) => (
                            <div key={idx} className="relative z-10 flex flex-col items-center text-center">
                                <div className="w-24 h-24 rounded-full bg-[var(--bg-secondary)] border-4 border-[var(--border-color)] flex items-center justify-center text-3xl font-black text-blue-600 dark:text-blue-400 mb-6 shadow-xl shadow-blue-500/5">
                                    {item.step}
                                </div>
                                <h3 className="text-2xl font-bold mb-3">{item.title}</h3>
                                <p className="text-[var(--text-secondary)] max-w-xs">{item.desc}</p>
                            </div>
                        ))}
                    </div>
                </div>
            </section>

            {/* Testimonials */}
            <section className="py-24 bg-[var(--bg-secondary)]">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                    <div className="text-center mb-16">
                        <h2 className="text-3xl md:text-4xl font-black text-[var(--text-primary)] mb-6">Loved by Instructors & Creators</h2>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
                        {[
                            {
                                quote: "Vid2Doc saves me hours every week. I can turn my lecture recordings into study notes for my students instantly.",
                                author: "Sarah Jenkins",
                                role: "Professor, MIT"
                            },
                            {
                                quote: "The accuracy of the screenshots is amazing. It captures exactly what I'm talking about at the right moment.",
                                author: "Mike Chen",
                                role: "Tech YouTuber"
                            },
                            {
                                quote: "Essential tool for our internal training. We convert all our Zoom training sessions into documented procedures.",
                                author: "Elena Rodriguez",
                                role: "HR Director, TechCorp"
                            }
                        ].map((testimonial, idx) => (
                            <div key={idx} className="p-8 bg-[var(--bg-primary)] rounded-3xl border border-[var(--border-color)] relative">
                                <div className="flex gap-1 text-yellow-400 mb-4">
                                    {[1, 2, 3, 4, 5].map(i => <Star key={i} className="w-5 h-5 fill-current" />)}
                                </div>
                                <p className="text-[var(--text-secondary)] text-lg mb-6 italic">"{testimonial.quote}"</p>
                                <div className="flex items-center gap-4">
                                    <div className="w-12 h-12 rounded-full bg-blue-100 dark:bg-blue-900/30 flex items-center justify-center text-blue-600 dark:text-blue-400 font-bold text-lg">
                                        {testimonial.author.charAt(0)}
                                    </div>
                                    <div>
                                        <p className="font-bold text-[var(--text-primary)]">{testimonial.author}</p>
                                        <p className="text-sm text-[var(--text-secondary)]">{testimonial.role}</p>
                                    </div>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            </section>

            {/* CTA Section */}
            <section className="py-24 bg-blue-600 relative overflow-hidden">
                <div className="absolute top-0 right-0 w-1/2 h-full bg-blue-500/20 skew-x-12 transform origin-top-right"></div>
                <div className="max-w-4xl mx-auto px-4 text-center relative z-10">
                    <h2 className="text-4xl sm:text-5xl font-black text-white mb-8">Ready to transform your content?</h2>
                    <p className="text-blue-100 text-xl mb-10 max-w-2xl mx-auto">Join thousands of users who are saving time and creating better documentation today.</p>
                    <div className="flex flex-col sm:flex-row gap-4 justify-center">
                        <Link to="/register">
                            <Button className="h-16 px-10 text-xl !bg-white !text-blue-600 hover:!bg-blue-50 font-bold rounded-full shadow-lg transition-all hover:scale-105 border-0">
                                Get Started for Free
                            </Button>
                        </Link>
                        <Link to="/pricing">
                            <Button variant="secondary" className="h-16 px-10 text-xl bg-blue-700 text-white border-blue-500 hover:bg-blue-800 rounded-full font-bold">
                                View Pricing
                            </Button>
                        </Link>
                    </div>
                    <p className="mt-6 text-blue-200 text-sm font-medium">Free plan includes 10 videos/month. No credit card required.</p>
                </div>
            </section>
        </div>
    );
};

export default Home;
