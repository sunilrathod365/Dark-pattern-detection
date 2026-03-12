import type { Metadata } from 'next';
import '../styles/globals.css';

export const metadata: Metadata = {
    title: 'Dark Pattern Detection | AI-Powered UI/UX Analysis',
    description: 'Detect deceptive design patterns in websites and applications using Computer Vision and Natural Language Processing',
    keywords: ['dark patterns', 'UI/UX', 'design ethics', 'AI', 'machine learning'],
};

export default function RootLayout({
    children,
}: {
    children: React.ReactNode;
}) {
    return (
        <html lang="en">
            <body>{children}</body>
        </html>
    );
}
