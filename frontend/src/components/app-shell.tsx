"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import type { ReactNode } from "react";

type AppShellProps = {
  title: string;
  subtitle: string;
  focus: string;
  children: ReactNode;
  actions?: ReactNode;
};

const navItems = [
  { href: "/", label: "Dashboard" },
  { href: "/proposals", label: "Proposals" },
  { href: "/monitoring", label: "Monitoring" },
  { href: "/planning", label: "Planning" },
  { href: "/workspace", label: "Workspace" },
];

const navLabels: Record<string, string> = navItems.reduce<Record<string, string>>((acc, item) => {
  acc[item.href] = item.label;
  return acc;
}, {});

export function AppShell({ title, subtitle, focus, children, actions }: AppShellProps) {
  const pathname = usePathname();
  const crumbs = pathname
    .split("/")
    .filter(Boolean)
    .reduce<Array<{ href: string; label: string }>>(
      (acc, segment) => {
        const href = `${acc.length ? acc[acc.length - 1].href : ""}/${segment}`;
        acc.push({
          href,
          label: navLabels[href] ?? segment.charAt(0).toUpperCase() + segment.slice(1),
        });
        return acc;
      },
      [{ href: "/", label: navLabels["/"] ?? "Dashboard" }],
    );

  return (
    <div className="layout">
      <aside className="sidebar">
        <h1>Social Ops</h1>
        <p className="sidebar-subtitle">Proposal-first growth workflow</p>
        <ul>
          {navItems.map((item) => {
            const isActive = pathname === item.href;
            return (
              <li key={item.href}>
                <Link className={isActive ? "active" : ""} href={item.href}>
                  {item.label}
                </Link>
              </li>
            );
          })}
        </ul>
      </aside>
      <main className="main">
        <nav className="breadcrumbs" aria-label="Breadcrumb">
          {crumbs.map((crumb, index) => {
            const isCurrent = index === crumbs.length - 1;
            return (
              <span key={crumb.href}>
                {index > 0 ? <span className="crumb-divider">/</span> : null}
                {isCurrent ? (
                  <span className="crumb-current">{crumb.label}</span>
                ) : (
                  <Link href={crumb.href}>{crumb.label}</Link>
                )}
              </span>
            );
          })}
        </nav>
        <div className="page-header">
          <div>
            <h2>{title}</h2>
            <p>{subtitle}</p>
          </div>
          {actions ? <div>{actions}</div> : null}
        </div>
        <section className="focus-banner" aria-label="Current focus">
          <strong>Current focus:</strong>
          <span>{focus}</span>
        </section>
        {children}
      </main>
    </div>
  );
}
