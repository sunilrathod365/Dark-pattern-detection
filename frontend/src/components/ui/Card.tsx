/**
 * Reusable Card component
 */

import React from 'react';

interface CardProps {
    children: React.ReactNode;
    className?: string;
    hover?: boolean;
}

export default function Card({ children, className = '', hover = false }: CardProps) {
    const baseStyles =
        'bg-white dark:bg-gray-800 rounded-xl shadow-md p-6 transition-all duration-200';

    const hoverStyles = hover
        ? 'hover:shadow-xl hover:-translate-y-1 cursor-pointer'
        : '';

    return (
        <div className={`${baseStyles} ${hoverStyles} ${className}`}>
            {children}
        </div>
    );
}
