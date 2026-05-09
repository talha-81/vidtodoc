import { useState } from 'react';
import Button from '../components/Button';
import { Mail, MessageSquare } from 'lucide-react';

const Contact = () => {
    const [formData, setFormData] = useState({
        name: '',
        email: '',
        subject: '',
        message: ''
    });
    const [loading, setLoading] = useState(false);
    const [submitted, setSubmitted] = useState(false);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setLoading(true);
        // Simulate API call
        await new Promise(resolve => setTimeout(resolve, 1500));
        setLoading(false);
        setSubmitted(true);
    };

    return (
        <div className="bg-[var(--bg-primary)] min-h-screen pt-12 pb-24 transition-colors duration-300">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <div className="text-center mb-16">
                    <h1 className="text-4xl font-black text-[var(--text-primary)] mb-4">Get in Touch</h1>
                    <p className="text-xl text-[var(--text-secondary)] max-w-2xl mx-auto">
                        Have questions about Vid2Doc? We're here to help. Chat with our team or send us a message.
                    </p>
                </div>

                <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 lg:gap-24">
                    {/* Contact Info */}
                    <div>
                        <div className="bg-[var(--bg-secondary)] rounded-2xl p-8 mb-8 border border-[var(--border-color)]">
                            <h3 className="text-xl font-bold text-[var(--text-primary)] mb-6">Contact Information</h3>
                            <div className="space-y-6">
                                <div className="flex items-start gap-4">
                                    <div className="w-10 h-10 rounded-lg bg-blue-100 dark:bg-blue-900/30 flex items-center justify-center text-blue-600 dark:text-blue-400 flex-shrink-0">
                                        <Mail size={20} />
                                    </div>
                                    <div>
                                        <p className="font-bold text-[var(--text-primary)]">Email Us</p>
                                        <p className="text-[var(--text-secondary)]">support@vid2doc.com</p>
                                        <p className="text-[var(--text-secondary)]">sales@vid2doc.com</p>
                                    </div>
                                </div>
                                <div className="flex items-start gap-4">
                                    <div className="w-10 h-10 rounded-lg bg-blue-100 dark:bg-blue-900/30 flex items-center justify-center text-blue-600 dark:text-blue-400 flex-shrink-0">
                                        <MessageSquare size={20} />
                                    </div>
                                    <div>
                                        <p className="font-bold text-[var(--text-primary)]">Live Chat</p>
                                        <p className="text-[var(--text-secondary)]">Available Mon-Fri</p>
                                        <p className="text-[var(--text-secondary)]">9am - 5pm EST</p>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>

                    {/* Contact Form */}
                    <div className="bg-[var(--bg-secondary)] rounded-2xl shadow-xl shadow-[var(--shadow-color)] border border-[var(--border-color)] p-8">
                        {submitted ? (
                            <div className="text-center py-12">
                                <div className="w-16 h-16 bg-green-100 dark:bg-green-900/30 text-green-600 dark:text-green-400 rounded-full flex items-center justify-center mx-auto mb-4">
                                    <svg className="w-8 h-8" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                                    </svg>
                                </div>
                                <h3 className="text-2xl font-bold text-[var(--text-primary)] mb-2">Message Sent!</h3>
                                <p className="text-[var(--text-secondary)]">Thanks for reaching out. We'll get back to you shortly.</p>
                                <Button
                                    className="mt-6"
                                    variant="secondary"
                                    onClick={() => setSubmitted(false)}
                                >
                                    Send another message
                                </Button>
                            </div>
                        ) : (
                            <form onSubmit={handleSubmit} className="space-y-6">
                                <div className="grid grid-cols-2 gap-6">
                                    <div className="w-full">
                                        <label className="block text-sm font-semibold text-[var(--text-secondary)] mb-2 ml-1">
                                            Name
                                            <span className="text-red-500 ml-1">*</span>
                                        </label>
                                        <input
                                            type="text"
                                            value={formData.name}
                                            onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                                            placeholder="John Doe"
                                            required
                                            className="w-full px-4 py-3.5 bg-[var(--bg-primary)] border border-[var(--border-color)] rounded-xl outline-none transition-all duration-200 text-[var(--text-primary)] placeholder-gray-400 font-medium hover:border-gray-400 dark:hover:border-gray-500 focus:ring-2 focus:ring-blue-600/20 focus:border-blue-600"
                                        />
                                    </div>
                                    <div className="w-full">
                                        <label className="block text-sm font-semibold text-[var(--text-secondary)] mb-2 ml-1">
                                            Email
                                            <span className="text-red-500 ml-1">*</span>
                                        </label>
                                        <input
                                            type="email"
                                            value={formData.email}
                                            onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                                            placeholder="john@example.com"
                                            required
                                            className="w-full px-4 py-3.5 bg-[var(--bg-primary)] border border-[var(--border-color)] rounded-xl outline-none transition-all duration-200 text-[var(--text-primary)] placeholder-gray-400 font-medium hover:border-gray-400 dark:hover:border-gray-500 focus:ring-2 focus:ring-blue-600/20 focus:border-blue-600"
                                        />
                                    </div>
                                </div>
                                <div className="w-full">
                                    <label className="block text-sm font-semibold text-[var(--text-secondary)] mb-2 ml-1">
                                        Subject
                                        <span className="text-red-500 ml-1">*</span>
                                    </label>
                                    <input
                                        type="text"
                                        value={formData.subject}
                                        onChange={(e) => setFormData({ ...formData, subject: e.target.value })}
                                        placeholder="How can we help?"
                                        required
                                        className="w-full px-4 py-3.5 bg-[var(--bg-primary)] border border-[var(--border-color)] rounded-xl outline-none transition-all duration-200 text-[var(--text-primary)] placeholder-gray-400 font-medium hover:border-gray-400 dark:hover:border-gray-500 focus:ring-2 focus:ring-blue-600/20 focus:border-blue-600"
                                    />
                                </div>
                                <div>
                                    <label className="block text-sm font-semibold text-[var(--text-secondary)] mb-1 ml-1">
                                        Message
                                        <span className="text-red-500 ml-1">*</span>
                                    </label>
                                    <textarea
                                        value={formData.message}
                                        onChange={(e) => setFormData({ ...formData, message: e.target.value })}
                                        rows={4}
                                        className="w-full px-4 py-3.5 bg-[var(--bg-primary)] border border-[var(--border-color)] rounded-xl outline-none transition-all duration-200 text-[var(--text-primary)] placeholder-gray-400 font-medium hover:border-gray-400 dark:hover:border-gray-500 focus:ring-2 focus:ring-blue-600/20 focus:border-blue-600 resize-none"
                                        placeholder="Tell us more about your inquiry..."
                                        required
                                    />
                                </div>
                                <Button
                                    type="submit"
                                    variant="primary"
                                    className="w-full h-12 text-base"
                                    loading={loading}
                                >
                                    Send Message
                                </Button>
                            </form>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Contact;
