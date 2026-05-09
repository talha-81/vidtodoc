

const TermsOfService = () => {
    return (
        <div className="bg-[var(--bg-primary)] min-h-screen py-12 px-4 sm:px-6 lg:px-8 transition-colors duration-300">
            <div className="max-w-4xl mx-auto prose prose-blue dark:prose-invert">
                <h1 className="text-4xl font-black text-[var(--text-primary)] mb-8">Terms of Service</h1>

                <p className="text-[var(--text-secondary)] mb-6">Last updated: {new Date().toLocaleDateString()}</p>

                <div className="space-y-8 text-[var(--text-secondary)]">
                    <section>
                        <h2 className="text-2xl font-bold text-[var(--text-primary)] mb-4">1. Acceptance of Terms</h2>
                        <p>
                            By accessing and using Vid2Doc, you agree to be bound by these Terms of Service. If you do not agree to these terms, please do not use our service.
                        </p>
                    </section>

                    <section>
                        <h2 className="text-2xl font-bold text-[var(--text-primary)] mb-4">2. Description of Service</h2>
                        <p>
                            Vid2Doc provides AI-powered video-to-document conversion services. We reserve the right to modify, suspend, or discontinue the service at any time without notice.
                        </p>
                    </section>

                    <section>
                        <h2 className="text-2xl font-bold text-[var(--text-primary)] mb-4">3. User Accounts</h2>
                        <ul className="list-disc pl-5 space-y-2">
                            <li>You act responsibly for maintaining the security of your account credentials.</li>
                            <li>You are responsible for all activities that occur under your account.</li>
                            <li>We reserve the right to terminate accounts that violate these terms.</li>
                        </ul>
                    </section>

                    <section>
                        <h2 className="text-2xl font-bold text-[var(--text-primary)] mb-4">4. Usage Limits</h2>
                        <p>
                            Service usage is subject to the limits of your subscription plan (e.g., Free or Pro tier). Automated scraping or abuse of the API is strictly prohibited.
                        </p>
                    </section>

                    <section>
                        <h2 className="text-2xl font-bold text-[var(--text-primary)] mb-4">5. Intellectual Property</h2>
                        <p>
                            You retain rights to the content you process through our service. Vid2Doc retains rights to the software, design, and technology used to provide the service.
                        </p>
                    </section>

                    <section>
                        <h2 className="text-2xl font-bold text-[var(--text-primary)] mb-4">6. Limitation of Liability</h2>
                        <p>
                            Vid2Doc is provided "as is" without warranties of any kind. We shall not be liable for any indirect, incidental, or consequential damages resulting from your use of the service.
                        </p>
                    </section>
                </div>
            </div>
        </div>
    );
};

export default TermsOfService;
