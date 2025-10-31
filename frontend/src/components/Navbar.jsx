import React from 'react';
import { Link, NavLink } from 'react-router-dom';

export default function Navbar({ onNavigate }) {
  const links = [
    { name: 'Home', href: '/', key: 'home' },
    { name: 'About', href: '/about', key: 'about' },
    { name: 'Categories', href: '/categories', key: 'categories' },
    { name: 'Contact', href: '/contact', key: 'contact' },
  ];

  return (
    <header className="">
      <div className="container-max flex items-center justify-between h-16">
        <Link to="/" className="flex items-center gap-2 font-bold tracking-wide">
          <span className="text-accent">AI</span>
          <span className="text-white">RecoSys</span>
        </Link>
        <nav className="hidden sm:flex items-center gap-6 text-sm">
          {links.map((l) => (
            <NavLink
              key={l.name}
              to={l.href}
              onClick={(e) => {
                if (onNavigate) {
                  e.preventDefault();
                  onNavigate(l.key);
                }
              }}
              className={({ isActive }) =>
                `relative transition-colors ${isActive ? 'text-accent' : 'text-gray-200 hover:text-white'}`
              }
            >
              {l.name}
              <span className="absolute -bottom-2 left-0 h-0.5 bg-accent transition-all duration-300" style={{ width: '100%', opacity: 0.2 }} />
            </NavLink>
          ))}
        </nav>
        <button className="sm:hidden btn-red px-3 py-1">Menu</button>
      </div>
      <div className="h-[1px] bg-gradient-to-r from-transparent via-accent/40 to-transparent" />
    </header>
  );
}
