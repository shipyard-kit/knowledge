---
title: "AI Workspace Top-Level Architecture and Long-Term Project Design: Series Guide and Table of Contents"
description: Reading guide and index for the 5-part AI Workspace top-level architecture and long-term design series covering vision, organization boundaries, declarative contracts, Lego model, product evolution, Lab & XConnect, governance, and roadmap.
entity: xworkmate
doc_type: architecture
lang: en
slug: ai-workspace-architecture-vision
status: published
date: 2026-10-06
author: shenlan
category: design
tags:
- ai-workspace
- architecture
- vision
- roadmap
weight: 0
series: ai-workspace-architecture-vision
---

# AI Workspace Top-Level Architecture and Long-Term Project Design: Series Guide and Table of Contents

> **Status**: Vision / Architecture Draft  
> **Scope**: Top-level architecture, organizational boundaries, declarative model, and roadmap  
> **Non-goal**: This series does not specify implementation code, concrete frameworks, or single-vendor solutions

## Guide

This series was split by chapter from the original monolithic document *AI Workspace Top-Level Architecture and Long-Term Project Design*, preserving the original meaning. Reading in order is recommended: start with the vision and organization boundaries, then the overall architecture and core declarative contract, followed by the composition model, product evolution, and runtime layer boundaries, concluding with governance rules and the roadmap.

## Table of Contents

1. [Vision and Long-Term Boundaries of the Four Organizations](01-vision-and-org-boundaries.md): Core division of labor—Lab discovers building blocks → XConnect standardizes connectivity blocks → Infra runs blocks → Services composes them into products.
2. [Overall Architecture and the Declarative Workspace Specification Contract](02-architecture-and-workspace-spec.md): The four verbs represent a flow of responsibilities rather than a mandatory linear deployment sequence. Production Workspaces are typically composed by Services orchestrating XConnect capabilities and asking Infra to run them in the target environment.
3. [Two-Tier Lego Model, Three Consumption Interfaces, and Three-Stage Product Evolution](03-lego-model-and-product-evolution.md): `ai-desktop-lab` serves as a reference implementation source for Desktop Modules and Profiles—XLaunch/XDock as desktop interaction Modules, Remote Desktop as a Desktop Access Module, and isobuilder as an Image/Delivery Tooling Module.
4. [Services Layer, Lab Lifecycle, XConnect, and Infra](04-services-lab-xconnect-infra.md): Insights from studying StartFast define the Product Shell—Services needs clear Auth, Billing, Onboarding, Workspace management, API, and SEO capabilities to turn underlying complexity into an understandable product experience, without coupling to any specific framework.
5. [Architecture Governance, Roadmap, and North Star (with Glossary)](05-governance-roadmap-north-star.md): Dependencies should point toward stable Contracts rather than reverse-depending on concrete repositories. Cross-organization changes require versioning, Owners, compatibility windows, migration notes, and rollback strategies.
