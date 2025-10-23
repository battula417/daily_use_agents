"""Reflex configuration file for Daily Use AI Agents."""

import reflex as rx

config = rx.Config(
    app_name="daily_use_agents",
    disable_plugins=["reflex.plugins.sitemap.SitemapPlugin"],
)
