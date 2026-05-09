import type { CardProps } from '../types';

/**
 * Reusable Card component for layout and grouping.
 * 
 * @param {CardProps} props - The properties for the card.
 * @param {React.ReactNode} props.children - The content to display inside the card.
 * @param {string} [props.title] - Optional title for the card.
 * @param {string} [props.className=''] - Additional CSS classes.
 * @param {function} [props.onClick] - Click event handler.
 * @param {string} [props.id] - Optional ID for the card element.
 * 
 * @returns {JSX.Element} The rendered Card component.
 */
const Card = ({ children, title, className = '', onClick, id }: CardProps) => {
    return (
        <div
            id={id}
            className={`emerald-card transition-all duration-300 ${onClick ? 'cursor-pointer hover:scale-[1.01]' : ''
                } ${className}`}
            onClick={onClick}
        >
            {title && <h3 className="text-xl font-bold mb-4 text-[var(--text-primary)]">{title}</h3>}
            {children}
        </div>
    );
};

export default Card;
