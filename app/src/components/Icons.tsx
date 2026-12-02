import type { SVGProps } from 'react';

type IconProps = SVGProps<SVGSVGElement> & { size?: number };

function base({ size = 20, ...props }: IconProps) {
  return {
    width: size,
    height: size,
    viewBox: '0 0 24 24',
    fill: 'none',
    stroke: 'currentColor',
    strokeWidth: 1.5,
    strokeLinecap: 'round' as const,
    strokeLinejoin: 'round' as const,
    'aria-hidden': true,
    ...props,
  };
}

export function ArrowRight(props: IconProps) {
  return <svg {...base(props)}><path d="M4 12h15" /><path d="m13 6 6 6-6 6" /></svg>;
}

export function ArrowLeft(props: IconProps) {
  return <svg {...base(props)}><path d="M20 12H5" /><path d="m11 18-6-6 6-6" /></svg>;
}

export function ArrowUpRight(props: IconProps) {
  return <svg {...base(props)}><path d="M7 17 17 7" /><path d="M8 7h9v9" /></svg>;
}

export function ChevronDown(props: IconProps) {
  return <svg {...base(props)}><path d="m6 9 6 6 6-6" /></svg>;
}

export function ChevronRight(props: IconProps) {
  return <svg {...base(props)}><path d="m9 6 6 6-6 6" /></svg>;
}

export function Menu(props: IconProps) {
  return <svg {...base(props)}><path d="M4 7h16M4 12h16M4 17h16" /></svg>;
}

export function Close(props: IconProps) {
  return <svg {...base(props)}><path d="m6 6 12 12M18 6 6 18" /></svg>;
}

export function Play(props: IconProps) {
  return <svg {...base(props)}><path d="m8 5 11 7-11 7V5Z" /></svg>;
}

export function Check(props: IconProps) {
  return <svg {...base(props)}><path d="m5 12 4.5 4.5L19 7" /></svg>;
}

export function Alert(props: IconProps) {
  return <svg {...base(props)}><path d="M12 3 2.5 20h19L12 3Z" /><path d="M12 9v5M12 17h.01" /></svg>;
}

export function Hint(props: IconProps) {
  return <svg {...base(props)}><path d="M9 18h6" /><path d="M10 21h4" /><path d="M12 3a6 6 0 0 0-3.5 10.9c.6.4 1 1.1 1 1.9V17h5v-1.2c0-.8.4-1.5 1-1.9A6 6 0 0 0 12 3Z" /></svg>;
}

export function Database(props: IconProps) {
  return <svg {...base(props)}><ellipse cx="12" cy="5.5" rx="8" ry="3" /><path d="M4 5.5v6c0 1.7 3.6 3 8 3s8-1.3 8-3v-6" /><path d="M4 11.5v6c0 1.7 3.6 3 8 3s8-1.3 8-3v-6" /></svg>;
}

export function Table(props: IconProps) {
  return <svg {...base(props)}><rect x="3" y="4" width="18" height="16" rx="1" /><path d="M3 9h18M9 9v11M15 9v11" /></svg>;
}

export function ChartBar(props: IconProps) {
  return <svg {...base(props)}><path d="M4 20V9M10 20V4M16 20v-7M22 20H2" /></svg>;
}

export function ChartLine(props: IconProps) {
  return <svg {...base(props)}><path d="M3 20h18" /><path d="m4 15 5-5 4 3 7-8" /></svg>;
}

export function Scatter(props: IconProps) {
  return <svg {...base(props)}><circle cx="6" cy="15" r="1.2" /><circle cx="10" cy="9" r="1.2" /><circle cx="15" cy="13" r="1.2" /><circle cx="19" cy="6" r="1.2" /><path d="M3 20h18M4 4v16" /></svg>;
}

export function Book(props: IconProps) {
  return <svg {...base(props)}><path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v16H6.5A2.5 2.5 0 0 0 4 21.5v-16Z" /><path d="M4 18.5A2.5 2.5 0 0 1 6.5 16H20" /></svg>;
}

export function Path(props: IconProps) {
  return <svg {...base(props)}><circle cx="6" cy="5" r="2" /><circle cx="18" cy="19" r="2" /><path d="M8 5h5a5 5 0 0 1 0 10H9a4 4 0 0 0 0 8h7" /></svg>;
}

export function Folder(props: IconProps) {
  return <svg {...base(props)}><path d="M3 7a2 2 0 0 1 2-2h5l2 3h7a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7Z" /></svg>;
}

export function Award(props: IconProps) {
  return <svg {...base(props)}><circle cx="12" cy="9" r="5" /><path d="m8.5 13-1.5 8 5-3 5 3-1.5-8" /></svg>;
}

export function Flame(props: IconProps) {
  return <svg {...base(props)}><path d="M12 3c1 4-3 5-3 9a3 3 0 0 0 6 0c0-1-.5-2-1-3 3 1 4 3 4 5a6 6 0 0 1-12 0c0-4 3-7 6-11Z" /></svg>;
}

export function User(props: IconProps) {
  return <svg {...base(props)}><circle cx="12" cy="8" r="4" /><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6" /></svg>;
}

export function Settings(props: IconProps) {
  return <svg {...base(props)}><circle cx="12" cy="12" r="3" /><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.9l.1.1-2.8 2.8-.1-.1a1.7 1.7 0 0 0-1.9-.3 1.7 1.7 0 0 0-1 1.5V21h-4v-.1a1.7 1.7 0 0 0-1-1.5 1.7 1.7 0 0 0-1.9.3l-.1.1L4.2 17l.1-.1a1.7 1.7 0 0 0 .3-1.9 1.7 1.7 0 0 0-1.5-1H3v-4h.1a1.7 1.7 0 0 0 1.5-1 1.7 1.7 0 0 0-.3-1.9L4.2 7 7 4.2l.1.1a1.7 1.7 0 0 0 1.9.3 1.7 1.7 0 0 0 1-1.5V3h4v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.9-.3l.1-.1L19.8 7l-.1.1a1.7 1.7 0 0 0-.3 1.9 1.7 1.7 0 0 0 1.5 1h.1v4h-.1a1.7 1.7 0 0 0-1.5 1Z" /></svg>;
}

export function Search(props: IconProps) {
  return <svg {...base(props)}><circle cx="11" cy="11" r="7" /><path d="m20 20-4-4" /></svg>;
}

export function Clock(props: IconProps) {
  return <svg {...base(props)}><circle cx="12" cy="12" r="9" /><path d="M12 7v5l3 2" /></svg>;
}

export function Lock(props: IconProps) {
  return <svg {...base(props)}><rect x="5" y="10" width="14" height="10" rx="1.5" /><path d="M8 10V7a4 4 0 0 1 8 0v3" /></svg>;
}

export function Eye(props: IconProps) {
  return <svg {...base(props)}><path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6S2 12 2 12Z" /><circle cx="12" cy="12" r="2.5" /></svg>;
}

export function Copy(props: IconProps) {
  return <svg {...base(props)}><rect x="8" y="8" width="12" height="12" rx="1.5" /><path d="M16 8V4H4v12h4" /></svg>;
}

export function Download(props: IconProps) {
  return <svg {...base(props)}><path d="M12 3v12" /><path d="m7 10 5 5 5-5" /><path d="M4 21h16" /></svg>;
}

export function Spark(props: IconProps) {
  return <svg {...base(props)}><path d="m12 3 1.6 4.4L18 9l-4.4 1.6L12 15l-1.6-4.4L6 9l4.4-1.6L12 3Z" /><path d="m19 15 .8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8L19 15Z" /></svg>;
}

export function Command(props: IconProps) {
  return <svg {...base(props)}><path d="M9 6a3 3 0 1 0-3 3h12a3 3 0 1 0-3-3v12a3 3 0 1 0 3-3H6a3 3 0 1 0 3 3V6Z" /></svg>;
}

export function External(props: IconProps) {
  return <svg {...base(props)}><path d="M14 4h6v6" /><path d="M20 4 10 14" /><path d="M20 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1h5" /></svg>;
}

export function Rotate(props: IconProps) {
  return <svg {...base(props)}><path d="M4 4v6h6" /><path d="M4.5 10a8 8 0 1 1 2.2 8" /></svg>;
}

export function Sun(props: IconProps) {
  return (
    <svg {...base(props)}>
      <circle cx="12" cy="12" r="4" />
      <path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" />
    </svg>
  );
}

export function Moon(props: IconProps) {
  return (
    <svg {...base(props)}>
      <path d="M20.5 14.2A8.5 8.5 0 0 1 9.8 3.5 8.5 8.5 0 1 0 20.5 14.2Z" />
    </svg>
  );
}
