const About = () => {
    return (
        <div className="max-w-4xl mx-auto px-4 py-12 space-y-12 transition-colors duration-300">
            <div className="text-center space-y-4">
                <h1 className="text-4xl font-extrabold text-[var(--text-primary)] tracking-tight">About Vid2Doc</h1>
                <p className="text-xl text-[var(--text-secondary)] max-w-2xl mx-auto">
                    Empowering learners and creators through AI-driven documentation.
                </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-12 items-center">
                <div className="space-y-6">
                    <h2 className="text-2xl font-bold text-[var(--text-primary)]">Our Mission</h2>
                    <p className="text-[var(--text-secondary)] text-lg leading-relaxed">
                        We believe that knowledge should be accessible and easy to digest. Video is a powerful medium, but it's not always the best way to reference specific information later.
                    </p>
                    <p className="text-[var(--text-secondary)] text-lg leading-relaxed">
                        Vid2Doc bridge the gap by automatically generating structured, searchable, and printable documentation from your favorite video tutorials.
                    </p>
                </div>
                <div className="bg-[var(--accent-secondary)] rounded-3xl p-8 text-white shadow-2xl transform hover:rotate-2 transition-transform">
                    <div className="space-y-4">
                        <div className="h-12 w-12 bg-white/20 rounded-xl flex items-center justify-center">
                            <svg className="h-6 w-6 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
                            </svg>
                        </div>
                        <h3 className="text-2xl font-bold">Powered by Advanced AI</h3>
                        <p className="text-emerald-50">
                            Our system uses state-of-the-art Large Language Models and Computer Vision to understand content just like a human would.
                        </p>
                    </div>
                </div>

            </div>

            <div className="pt-12 border-t border-gray-200 dark:border-gray-700">
                <h2 className="text-2xl font-bold text-[var(--text-primary)] mb-8 text-center">Core Values</h2>
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-8">
                    {[
                        { title: 'Quality', desc: 'Precise transcriptions and relevant frame selection.' },
                        { title: 'Privacy', desc: 'Your processing history is yours and yours alone.' },
                        { title: 'Efficiency', desc: 'Save hours of manual note-taking and documentation.' }
                    ].map((value) => (
                        <div key={value.title} className="text-center space-y-2 p-6 rounded-2xl bg-[var(--bg-secondary)] transition-colors">
                            <h4 className="font-bold text-lg text-[var(--text-primary)]">{value.title}</h4>
                            <p className="text-[var(--text-secondary)]">{value.desc}</p>
                        </div>
                    ))}
                </div>
            </div>
        </div>
    );
};

export default About;
