const PrivacyPolicy = () => {
    return (
        <div className="bg-[var(--bg-primary)] min-h-screen py-12 px-4 sm:px-6 lg:px-8 transition-colors duration-300">
            <div className="max-w-4xl mx-auto prose prose-blue dark:prose-invert">
                <h1 className="text-4xl font-black text-[var(--text-primary)] mb-8">Privacy Policy</h1>

                <p className="text-[var(--text-secondary)] mb-6">Last updated: {new Date().toLocaleDateString()}</p>

                <div className="space-y-8 text-[var(--text-secondary)]">
                    <section>
                        <h2 className="text-2xl font-bold text-[var(--text-primary)] mb-4">1. Introduction</h2>
                        <p>
                            Welcome to Vid2Doc ("we," "our," or "us"). We are committed to protecting your privacy and ensuring the security of your personal information.
                            This Privacy Policy explains how we collect, use, disclosure, and safeguard your information when you use our website and services.
                        </p>
                    </section>

                    <section>
                        <h2 className="text-2xl font-bold text-[var(--text-primary)] mb-4">2. Information We Collect</h2>
                        <ul className="list-disc pl-5 space-y-2">
                            <li><strong>Account Information:</strong> When you register, we collect your email address and authentication credentials.</li>
                            <li><strong>Content Data:</strong> We process the videos you submit (URLs) and the generated documentation to provide our services.</li>
                            <li><strong>Usage Data:</strong> We collect information about how you interact with our service to improve performance and user experience.</li>
                        </ul>
                    </section>

                    <section>
                        <h2 className="text-2xl font-bold text-[var(--text-primary)] mb-4">3. How We Use Your Information</h2>
                        <p>We use the collected information for:</p>
                        <ul className="list-disc pl-5 space-y-2">
                            <li>Providing and maintaining our service.</li>
                            <li>Processing your video to document conversions.</li>
                            <li>Managing your account and subscription.</li>
                            <li>Communicating with you about updates and support.</li>
                        </ul>
                    </section>

                    <section>
                        <h2 className="text-2xl font-bold text-[var(--text-primary)] mb-4">4. Data Security</h2>
                        <p>
                            We implement appropriate technical and organizational security measures to protect your personal information.
                            However, please be aware that no method of transmission over the internet is 100% secure.
                        </p>
                    </section>

                    <section>
                        <h2 className="text-2xl font-bold text-[var(--text-primary)] mb-4">5. Contact Us</h2>
                        <p>
                            If you have any questions about this Privacy Policy, please contact us at: <a href="mailto:support@vid2doc.com" className="text-blue-600 dark:text-blue-400 hover:underline">support@vid2doc.com</a>
                        </p>
                    </section>
                </div>
            </div>
        </div>
    );
};

export default PrivacyPolicy;
