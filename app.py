from __future__ import annotations

from pathlib import Path
from typing import Any

import gradio as gr

from config.colors import COLOR_BUCKETS
from generation.pipeline import run_generation_pipeline
from library.ingest import ingest_style_image
from library.index_store import load_index
from library.matcher import match_reference_entries
from logging_utils.usage_logger import log_download


MODES = ["onbody", "flatlay"]
MODE_CHOICES = [("身体", "onbody"), ("平铺图", "flatlay")]
DEFAULT_CATEGORIES = ["necklace", "choker", "brooch", "earrings", "hairclip", "ring"]

APP_THEME = gr.themes.Base(
    primary_hue="red",
    secondary_hue="slate",
    neutral_hue="stone",
    radius_size="md",
    font=[gr.themes.GoogleFont("Noto Sans SC"), "sans-serif"],
    font_mono=["Consolas", "monospace"],
)

APP_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@400;500;700&family=Noto+Serif+SC:wght@600;700&display=swap');

:root {
  --rz-bg: #F0E7D6;
  --rz-panel: #F8F1E3;
  --rz-panel-2: #F4E8D4;
  --rz-input: #FBF4E7;
  --rz-input-soft: #EFE2CB;
  --rz-text: #2B241C;
  --rz-muted: #6F6353;
  --rz-accent: #C0492F;
  --rz-border: #CBBBA0;
  --rz-border-deep: #A88F6D;
  --rz-navy: #2F3A4A;
  --rz-shadow: rgba(43, 36, 28, 0.10);

  --body-background-fill: #F0E7D6;
  --background-fill-primary: #F0E7D6;
  --background-fill-secondary: #F8F1E3;
  --block-background-fill: #F8F1E3;
  --block-border-color: #CBBBA0;
  --block-title-background-fill: #EFE2CB;
  --input-background-fill: #FBF4E7;
  --input-border-color: #CBBBA0;
  --button-primary-background-fill: #C0492F;
  --button-primary-background-fill-hover: #A93D29;
  --button-primary-text-color: #FFF9F0;
  --button-secondary-background-fill: #EFE2CB;
  --button-secondary-background-fill-hover: #E6D4B9;
  --button-secondary-text-color: #2F3A4A;
}

html,
body,
.gradio-container,
.dark,
.dark .gradio-container {
  color-scheme: light !important;
  --body-background-fill: #F0E7D6 !important;
  --background-fill-primary: #F0E7D6 !important;
  --background-fill-secondary: #F8F1E3 !important;
  --block-background-fill: #F8F1E3 !important;
  --block-border-color: #CBBBA0 !important;
  --block-title-background-fill: #EFE2CB !important;
  --input-background-fill: #FBF4E7 !important;
  --input-border-color: #CBBBA0 !important;
  --body-text-color: #2B241C !important;
  --body-text-color-subdued: #6F6353 !important;
  --block-label-text-color: #2B241C !important;
  --block-title-text-color: #2B241C !important;
  --block-info-text-color: #2B241C !important;
  --input-placeholder-color: #8C7F6C !important;
}

body,
.gradio-container {
  background: var(--rz-bg) !important;
  color: var(--rz-text) !important;
  font-family: 'Noto Sans SC', sans-serif !important;
}

.rz-shell {
  max-width: 1280px;
  margin: 0 auto;
  padding: 22px 18px 36px;
}

.rz-header {
  margin: 2px 0 18px;
  padding-bottom: 14px;
  border-bottom: 1px solid var(--rz-border);
  position: relative;
}

.rz-header::after {
  content: "";
  position: absolute;
  left: 0;
  bottom: -1px;
  width: 168px;
  height: 2px;
  background: var(--rz-accent);
}

.rz-title {
  margin: 0;
  color: var(--rz-text);
  font-family: 'Noto Serif SC', serif;
  font-size: 32px;
  line-height: 1.15;
  letter-spacing: 0;
}

.rz-subtitle {
  margin-top: 8px;
  color: var(--rz-muted);
  font-size: 14px;
}

.rz-card,
.rz-library-card {
  position: relative;
  overflow: hidden;
  background:
    linear-gradient(180deg, rgba(255, 249, 238, 0.72), rgba(248, 241, 227, 0.94)),
    var(--rz-panel);
  border: 1px solid var(--rz-border);
  border-radius: 16px;
  box-shadow:
    inset 0 0 0 1px rgba(255, 252, 244, 0.76),
    inset 0 0 0 4px rgba(203, 187, 160, 0.18),
    0 16px 32px var(--rz-shadow);
  padding: 18px;
}

.rz-card::before,
.rz-library-card::before {
  content: "";
  position: absolute;
  inset: 10px;
  border: 1px solid rgba(168, 143, 109, 0.56);
  border-radius: 12px;
  pointer-events: none;
}

.rz-card > *,
.rz-library-card > * {
  position: relative;
  z-index: 1;
}

.rz-library-wrap {
  max-width: 820px;
  margin: 0 auto;
}

.rz-section-title {
  font-family: 'Noto Serif SC', serif;
  color: var(--rz-text);
  font-size: 20px;
  margin: 0 0 14px;
}

.rz-status,
.rz-status * {
  color: var(--rz-muted) !important;
  font-size: 13px !important;
  line-height: 1.45 !important;
}

.rz-product-image .image-container,
.rz-product-image img {
  max-height: 280px !important;
  aspect-ratio: 1 / 1 !important;
  object-fit: cover !important;
}

.rz-card .block,
.rz-card .form,
.rz-card .wrap,
.rz-card .panel,
.rz-card .container,
.rz-card .input-container,
.rz-card .image-container,
.rz-card .upload-container,
.rz-card .file-preview,
.rz-card .file-preview-holder,
.rz-card .gallery,
.rz-card .grid-wrap,
.rz-card .empty,
.rz-card .accordion,
.rz-library-card .block,
.rz-library-card .form,
.rz-library-card .wrap,
.rz-library-card .panel,
.rz-library-card .container,
.rz-library-card .input-container,
.rz-library-card .upload-container,
.rz-library-card .file-preview,
.rz-library-card .file-preview-holder,
.rz-library-card .accordion {
  background: var(--rz-input) !important;
  background-color: var(--rz-input) !important;
  border-color: var(--rz-border) !important;
  color: var(--rz-text) !important;
}

.rz-product-image .image-container,
.rz-reference-strip,
.rz-candidate-gallery,
.rz-reference-strip .gallery,
.rz-candidate-gallery .gallery,
.rz-reference-strip .grid-wrap,
.rz-candidate-gallery .grid-wrap,
.rz-reference-strip .empty,
.rz-candidate-gallery .empty {
  background:
    linear-gradient(135deg, rgba(251, 244, 231, 0.96), rgba(239, 226, 203, 0.78)) !important;
  border: 1px solid rgba(168, 143, 109, 0.64) !important;
  box-shadow:
    inset 0 0 0 1px rgba(255, 252, 244, 0.70),
    inset 0 0 28px rgba(203, 187, 160, 0.22) !important;
}

.rz-product-image .upload-container,
.rz-product-image .wrap,
.rz-product-image .empty {
  background:
    linear-gradient(135deg, rgba(251, 244, 231, 0.94), rgba(239, 226, 203, 0.84)) !important;
  color: var(--rz-muted) !important;
}

.rz-card svg,
.rz-library-card svg {
  color: var(--rz-muted) !important;
  stroke: var(--rz-muted) !important;
}

.rz-reference-strip {
  min-height: 150px;
}

.rz-reference-strip img {
  max-height: 120px !important;
  object-fit: cover !important;
  border-radius: 8px !important;
}

.rz-candidate-gallery {
  min-height: 520px;
}

.rz-candidate-gallery img {
  border-radius: 10px !important;
}

.rz-primary button,
button.primary {
  background: var(--rz-accent) !important;
  border-color: var(--rz-accent) !important;
  color: #FFF9F0 !important;
  font-weight: 700 !important;
}

.rz-secondary button {
  background: var(--rz-input-soft) !important;
  border-color: var(--rz-border) !important;
  color: var(--rz-navy) !important;
}

.rz-card button,
.rz-library-card button {
  border-radius: 10px !important;
}

.tabs {
  background: transparent !important;
}

.tab-nav button {
  color: var(--rz-muted) !important;
  border-radius: 10px 10px 0 0 !important;
}

.tab-nav button.selected {
  color: var(--rz-accent) !important;
  border-color: var(--rz-accent) !important;
}

label,
.block-title,
.block-label {
  color: var(--rz-text) !important;
  font-weight: 600 !important;
}

input,
textarea,
select {
  color: var(--rz-text) !important;
  -webkit-text-fill-color: var(--rz-text) !important;
  background: var(--rz-input) !important;
  border-color: var(--rz-border) !important;
}

.radio-group label,
.checkbox label,
.rz-card label span,
.rz-library-card label span {
  color: var(--rz-text) !important;
}

.rz-card [role="radio"],
.rz-library-card [role="radio"],
.rz-card [role="checkbox"],
.rz-library-card [role="checkbox"] {
  background: var(--rz-input-soft) !important;
  border-color: var(--rz-border) !important;
}

.rz-card [aria-checked="true"],
.rz-library-card [aria-checked="true"] {
  background: rgba(192, 73, 47, 0.14) !important;
  border-color: var(--rz-accent) !important;
  color: var(--rz-accent) !important;
}

.rz-card .label-wrap,
.rz-library-card .label-wrap {
  background: rgba(239, 226, 203, 0.68) !important;
  border-color: rgba(203, 187, 160, 0.72) !important;
  color: var(--rz-muted) !important;
}

.rz-card .accordion,
.rz-library-card .accordion {
  border-radius: 10px !important;
  box-shadow: inset 0 0 0 1px rgba(255, 252, 244, 0.55);
}

.rz-card .accordion summary,
.rz-library-card .accordion summary {
  color: var(--rz-text) !important;
  background: var(--rz-input-soft) !important;
}

.rz-status,
.rz-status p {
  background: transparent !important;
}

/* Visual cleanup: keep the paper feeling, remove nested frame noise. */
.rz-card,
.rz-library-card {
  overflow: visible !important;
  background: linear-gradient(180deg, #FBF4E7 0%, #F8F1E3 100%) !important;
  border: 1px solid #BDAA8B !important;
  border-radius: 18px !important;
  box-shadow: 0 12px 28px rgba(43, 36, 28, 0.10) !important;
  padding: 22px !important;
}

.rz-card::before,
.rz-library-card::before {
  display: none !important;
}

.rz-card .block,
.rz-card .form,
.rz-card .wrap,
.rz-card .panel,
.rz-card .container,
.rz-card .input-container,
.rz-card .accordion,
.rz-library-card .block,
.rz-library-card .form,
.rz-library-card .wrap,
.rz-library-card .panel,
.rz-library-card .container,
.rz-library-card .input-container,
.rz-library-card .accordion {
  background: transparent !important;
  border-color: transparent !important;
  box-shadow: none !important;
}

.rz-product-image .image-container,
.rz-product-image .upload-container,
.rz-reference-strip,
.rz-candidate-gallery,
.rz-reference-strip .gallery,
.rz-candidate-gallery .gallery,
.rz-reference-strip .grid-wrap,
.rz-candidate-gallery .grid-wrap,
.rz-reference-strip .empty,
.rz-candidate-gallery .empty {
  background: #FBF4E7 !important;
  border: 1px solid #BDAA8B !important;
  border-radius: 12px !important;
  box-shadow: inset 0 0 0 1px rgba(255, 252, 244, 0.70) !important;
}

.rz-product-image .image-container,
.rz-product-image .upload-container {
  border-style: dashed !important;
}

.rz-card label,
.rz-card label *,
.rz-card .block-label,
.rz-card .block-label *,
.rz-card .label-wrap,
.rz-card .label-wrap *,
.rz-library-card label,
.rz-library-card label *,
.rz-library-card .block-label,
.rz-library-card .block-label *,
.rz-library-card .label-wrap,
.rz-library-card .label-wrap * {
  color: var(--rz-text) !important;
  -webkit-text-fill-color: var(--rz-text) !important;
  opacity: 1 !important;
}

.rz-card .label-wrap,
.rz-library-card .label-wrap {
  background: transparent !important;
  border: 0 !important;
  padding-left: 0 !important;
}

.rz-card input,
.rz-card textarea,
.rz-card select,
.rz-card [role="combobox"],
.rz-card [data-testid="dropdown"],
.rz-library-card input,
.rz-library-card textarea,
.rz-library-card select,
.rz-library-card [role="combobox"],
.rz-library-card [data-testid="dropdown"] {
  background: #FFF8EC !important;
  color: var(--rz-text) !important;
  -webkit-text-fill-color: var(--rz-text) !important;
  border: 1px solid #CBBBA0 !important;
  border-radius: 10px !important;
  box-shadow: none !important;
}

.rz-card input::placeholder,
.rz-card textarea::placeholder,
.rz-library-card input::placeholder,
.rz-library-card textarea::placeholder {
  color: var(--rz-muted) !important;
  -webkit-text-fill-color: var(--rz-muted) !important;
  opacity: 0.8 !important;
}

.rz-card .radio-group label,
.rz-card .checkbox label,
.rz-library-card .radio-group label,
.rz-library-card .checkbox label {
  background: #EFE2CB !important;
  border: 1px solid #CBBBA0 !important;
  border-radius: 9px !important;
  color: var(--rz-text) !important;
}

.rz-card .radio-group label:has(input:checked),
.rz-library-card .radio-group label:has(input:checked) {
  background: rgba(192, 73, 47, 0.13) !important;
  border-color: var(--rz-accent) !important;
  color: var(--rz-accent) !important;
}

.rz-card .radio-group label:has(input:checked) *,
.rz-library-card .radio-group label:has(input:checked) * {
  color: var(--rz-accent) !important;
  -webkit-text-fill-color: var(--rz-accent) !important;
}

button.secondary,
.rz-secondary button {
  background: #E6D4B9 !important;
  border: 1px solid #BDAA8B !important;
  color: var(--rz-navy) !important;
  box-shadow: none !important;
}

button.secondary:hover,
.rz-secondary button:hover {
  background: #DDC7A7 !important;
}

.rz-card svg,
.rz-library-card svg {
  color: var(--rz-muted) !important;
  stroke: var(--rz-muted) !important;
}

.rz-section-title {
  margin-bottom: 16px !important;
}

/* Final form normalization: single-frame cards, readable labels. */
.rz-card,
.rz-library-card {
  background: #F8F1E3 !important;
  border: 1px solid #BDAA8B !important;
  border-radius: 16px !important;
  box-shadow: 0 10px 24px rgba(43, 36, 28, 0.09) !important;
}

.rz-card *,
.rz-library-card * {
  box-shadow: none !important;
}

.rz-card .block:not(.rz-product-image):not(.rz-reference-strip):not(.rz-candidate-gallery),
.rz-library-card .block:not(.rz-product-image):not(.rz-reference-strip):not(.rz-candidate-gallery),
.rz-card .form,
.rz-library-card .form,
.rz-card .wrap,
.rz-library-card .wrap,
.rz-card .container,
.rz-library-card .container,
.rz-card .input-container,
.rz-library-card .input-container {
  background: transparent !important;
  border: 0 !important;
}

.rz-product-image,
.rz-reference-strip,
.rz-candidate-gallery {
  background: #FBF4E7 !important;
  border: 1px solid #BDAA8B !important;
  border-radius: 12px !important;
}

.rz-product-image .wrap,
.rz-product-image .image-container,
.rz-product-image .upload-container,
.rz-product-image .empty,
.rz-reference-strip .gallery,
.rz-reference-strip .grid-wrap,
.rz-reference-strip .empty,
.rz-candidate-gallery .gallery,
.rz-candidate-gallery .grid-wrap,
.rz-candidate-gallery .empty {
  background: transparent !important;
  border: 0 !important;
  outline: 0 !important;
}

.rz-product-image .upload-container {
  border: 1px dashed #BDAA8B !important;
  border-radius: 10px !important;
}

.rz-card :is(label, .block-label, .label-wrap, .label-wrap span, .label-wrap label, .prose, .prose *, .wrap > label, .form > label),
.rz-library-card :is(label, .block-label, .label-wrap, .label-wrap span, .label-wrap label, .prose, .prose *, .wrap > label, .form > label) {
  color: #2B241C !important;
  -webkit-text-fill-color: #2B241C !important;
  opacity: 1 !important;
  background: transparent !important;
  border: 0 !important;
}

.rz-card .label-wrap,
.rz-library-card .label-wrap {
  display: inline-flex !important;
  width: auto !important;
  margin-bottom: 6px !important;
  padding: 0 4px !important;
  background: rgba(248, 241, 227, 0.88) !important;
}

.rz-card :is(input, textarea, select, [role="textbox"], [role="combobox"]),
.rz-library-card :is(input, textarea, select, [role="textbox"], [role="combobox"]) {
  color: #2B241C !important;
  -webkit-text-fill-color: #2B241C !important;
  background: #FFF8EC !important;
  border: 1px solid #CBBBA0 !important;
  border-radius: 10px !important;
}

.rz-card :is(input, textarea, select, [role="textbox"], [role="combobox"]) *,
.rz-library-card :is(input, textarea, select, [role="textbox"], [role="combobox"]) * {
  color: #2B241C !important;
  -webkit-text-fill-color: #2B241C !important;
}

.rz-card :is(.radio-group, .checkbox-group, [role="radiogroup"]) label,
.rz-library-card :is(.radio-group, .checkbox-group, [role="radiogroup"]) label,
.rz-card :is(.radio-group, .checkbox-group, [role="radiogroup"]) label *,
.rz-library-card :is(.radio-group, .checkbox-group, [role="radiogroup"]) label * {
  color: #2B241C !important;
  -webkit-text-fill-color: #2B241C !important;
}

.rz-card :is(.radio-group, .checkbox-group, [role="radiogroup"]) label,
.rz-library-card :is(.radio-group, .checkbox-group, [role="radiogroup"]) label {
  background: #EFE2CB !important;
  border: 1px solid #CBBBA0 !important;
  border-radius: 9px !important;
}

.rz-card :is(.radio-group, .checkbox-group, [role="radiogroup"]) label:has(input:checked),
.rz-library-card :is(.radio-group, .checkbox-group, [role="radiogroup"]) label:has(input:checked) {
  background: rgba(192, 73, 47, 0.14) !important;
  border-color: #C0492F !important;
}

.rz-card :is(button, button *),
.rz-library-card :is(button, button *) {
  -webkit-text-fill-color: currentColor !important;
}
"""


APP_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@400;500;700&family=Noto+Serif+SC:wght@600;700&display=swap');

:root,
.dark {
  color-scheme: light !important;
  --rz-bg: #F0E7D6;
  --rz-panel: #F8F1E3;
  --rz-field: #FFF8EC;
  --rz-field-soft: #F5E8D1;
  --rz-text: #2B241C;
  --rz-muted: #6F6353;
  --rz-accent: #C0492F;
  --rz-border: #CBBBA0;
  --rz-border-strong: #B49F7D;
  --rz-navy: #2F3A4A;

  --body-background-fill: #F0E7D6 !important;
  --background-fill-primary: #F0E7D6 !important;
  --background-fill-secondary: #F8F1E3 !important;
  --block-background-fill: #F8F1E3 !important;
  --block-border-color: transparent !important;
  --input-background-fill: #FFF8EC !important;
  --input-border-color: #CBBBA0 !important;
  --body-text-color: #2B241C !important;
  --body-text-color-subdued: #6F6353 !important;
  --block-label-text-color: #2B241C !important;
  --block-title-text-color: #2B241C !important;
  --block-info-text-color: #2B241C !important;
  --input-placeholder-color: #8C7F6C !important;
}

body,
.gradio-container {
  background: var(--rz-bg) !important;
  color: var(--rz-text) !important;
  font-family: 'Noto Sans SC', sans-serif !important;
}

.rz-shell {
  max-width: 1280px;
  margin: 0 auto;
  padding: 24px 18px 40px;
}

.rz-header {
  margin-bottom: 18px;
  padding-bottom: 14px;
  border-bottom: 1px solid var(--rz-border);
  position: relative;
}

.rz-header::after {
  content: "";
  position: absolute;
  left: 0;
  bottom: -1px;
  width: 168px;
  height: 2px;
  background: var(--rz-accent);
}

.rz-title {
  margin: 0;
  color: var(--rz-text);
  font-family: 'Noto Serif SC', serif;
  font-size: 32px;
  line-height: 1.15;
  letter-spacing: 0;
}

.rz-subtitle {
  margin-top: 8px;
  color: var(--rz-muted);
  font-size: 14px;
}

.tabs,
.tabitem,
.tab-nav {
  background: transparent !important;
  border-color: var(--rz-border) !important;
}

.tab-nav button {
  color: var(--rz-muted) !important;
  background: transparent !important;
  border-radius: 0 !important;
}

.tab-nav button.selected {
  color: var(--rz-accent) !important;
  border-bottom-color: var(--rz-accent) !important;
}

.rz-card,
.rz-library-card {
  background: var(--rz-panel) !important;
  border: 1px solid var(--rz-border-strong) !important;
  border-radius: 16px !important;
  box-shadow: 0 12px 28px rgba(43, 36, 28, 0.08) !important;
  padding: 22px !important;
  overflow: visible !important;
}

.rz-card::before,
.rz-library-card::before {
  display: none !important;
}

.rz-library-wrap {
  max-width: 820px;
  margin: 0 auto;
}

.rz-section-title {
  margin: 0 0 18px;
  color: var(--rz-text);
  font-family: 'Noto Serif SC', serif;
  font-size: 20px;
  letter-spacing: 0;
}

.rz-card .block,
.rz-card .form,
.rz-card .wrap,
.rz-card .panel,
.rz-card .container,
.rz-card .input-container,
.rz-card .accordion,
.rz-library-card .block,
.rz-library-card .form,
.rz-library-card .wrap,
.rz-library-card .panel,
.rz-library-card .container,
.rz-library-card .input-container,
.rz-library-card .accordion {
  background: transparent !important;
  border: 0 !important;
  box-shadow: none !important;
}

.rz-card label,
.rz-card label *,
.rz-card .block-label,
.rz-card .block-label *,
.rz-card .label-wrap,
.rz-card .label-wrap *,
.rz-card [data-testid="block-label"],
.rz-card [data-testid="block-label"] *,
.rz-library-card label,
.rz-library-card label *,
.rz-library-card .block-label,
.rz-library-card .block-label *,
.rz-library-card .label-wrap,
.rz-library-card .label-wrap *,
.rz-library-card [data-testid="block-label"],
.rz-library-card [data-testid="block-label"] * {
  color: var(--rz-text) !important;
  -webkit-text-fill-color: var(--rz-text) !important;
  opacity: 1 !important;
  background: transparent !important;
  border: 0 !important;
}

.rz-card .label-wrap,
.rz-library-card .label-wrap {
  display: inline-flex !important;
  width: auto !important;
  margin-bottom: 6px !important;
  padding: 0 !important;
}

.rz-card input,
.rz-card textarea,
.rz-card select,
.rz-card [role="textbox"],
.rz-card [role="combobox"],
.rz-library-card input,
.rz-library-card textarea,
.rz-library-card select,
.rz-library-card [role="textbox"],
.rz-library-card [role="combobox"] {
  background: var(--rz-field) !important;
  border: 1px solid var(--rz-border) !important;
  border-radius: 10px !important;
  color: var(--rz-text) !important;
  -webkit-text-fill-color: var(--rz-text) !important;
  box-shadow: none !important;
}

.rz-card input::placeholder,
.rz-card textarea::placeholder,
.rz-library-card input::placeholder,
.rz-library-card textarea::placeholder {
  color: var(--rz-muted) !important;
  -webkit-text-fill-color: var(--rz-muted) !important;
  opacity: 0.75 !important;
}

.rz-card [role="radiogroup"] label,
.rz-card .radio-group label,
.rz-card .checkbox label,
.rz-library-card [role="radiogroup"] label,
.rz-library-card .radio-group label,
.rz-library-card .checkbox label {
  background: var(--rz-field-soft) !important;
  border: 1px solid var(--rz-border) !important;
  border-radius: 9px !important;
  color: var(--rz-text) !important;
  -webkit-text-fill-color: var(--rz-text) !important;
}

.rz-card [role="radiogroup"] label *,
.rz-card .radio-group label *,
.rz-card .checkbox label *,
.rz-library-card [role="radiogroup"] label *,
.rz-library-card .radio-group label *,
.rz-library-card .checkbox label * {
  color: var(--rz-text) !important;
  -webkit-text-fill-color: var(--rz-text) !important;
}

.rz-card [role="radiogroup"] label:has(input:checked),
.rz-card .radio-group label:has(input:checked),
.rz-library-card [role="radiogroup"] label:has(input:checked),
.rz-library-card .radio-group label:has(input:checked) {
  background: rgba(192, 73, 47, 0.14) !important;
  border-color: var(--rz-accent) !important;
}

.rz-product-image,
.rz-reference-strip,
.rz-candidate-gallery {
  background: var(--rz-field) !important;
  border: 1px solid var(--rz-border-strong) !important;
  border-radius: 12px !important;
  box-shadow: none !important;
}

.rz-product-image .wrap,
.rz-product-image .image-container,
.rz-product-image .upload-container,
.rz-product-image .empty,
.rz-reference-strip .gallery,
.rz-reference-strip .grid-wrap,
.rz-reference-strip .empty,
.rz-candidate-gallery .gallery,
.rz-candidate-gallery .grid-wrap,
.rz-candidate-gallery .empty {
  background: transparent !important;
  border: 0 !important;
  box-shadow: none !important;
}

.rz-product-image .upload-container {
  border: 1px dashed var(--rz-border-strong) !important;
  border-radius: 10px !important;
}

.rz-product-image .image-container,
.rz-product-image img {
  max-height: 280px !important;
  aspect-ratio: 1 / 1 !important;
  object-fit: cover !important;
}

.rz-reference-strip {
  min-height: 150px;
}

.rz-reference-strip img {
  max-height: 120px !important;
  object-fit: cover !important;
  border-radius: 8px !important;
}

.rz-candidate-gallery {
  min-height: 520px;
}

.rz-candidate-gallery img {
  border-radius: 10px !important;
}

.rz-status,
.rz-status *,
.rz-status p {
  background: transparent !important;
  color: var(--rz-muted) !important;
  font-size: 13px !important;
  line-height: 1.45 !important;
}

.rz-primary button,
button.primary {
  background: var(--rz-accent) !important;
  border: 1px solid var(--rz-accent) !important;
  border-radius: 10px !important;
  color: #FFF9F0 !important;
  -webkit-text-fill-color: #FFF9F0 !important;
  font-weight: 700 !important;
  box-shadow: none !important;
}

.rz-secondary button,
button.secondary {
  background: #E9D9BF !important;
  border: 1px solid var(--rz-border-strong) !important;
  border-radius: 10px !important;
  color: var(--rz-navy) !important;
  -webkit-text-fill-color: var(--rz-navy) !important;
  box-shadow: none !important;
}

.rz-card svg,
.rz-library-card svg {
  color: var(--rz-muted) !important;
  stroke: var(--rz-muted) !important;
}

footer {
  color: var(--rz-muted) !important;
}
"""


def _path_from_file(file_obj: Any) -> str:
    if isinstance(file_obj, str):
        return file_obj
    if hasattr(file_obj, "name"):
        return str(file_obj.name)
    if hasattr(file_obj, "path"):
        return str(file_obj.path)
    return str(file_obj)


def _parse_tags(tags_text: str | None) -> list[str]:
    if not tags_text:
        return []
    return [tag.strip() for tag in tags_text.split(",") if tag.strip()]


def ingest_batch(
    images: list[Any] | None,
    mode: str,
    color: str,
    category: str,
    quality_score: float,
    tags_text: str,
    notes: str,
) -> str:
    if not images:
        return "请先上传至少一张历史满意图。"

    saved = []
    for image in images:
        entry = ingest_style_image(
            image_path=_path_from_file(image),
            mode=mode,
            color=color,
            category=category.strip(),
            quality_score=int(quality_score),
            tags=_parse_tags(tags_text),
            notes=notes or "",
        )
        saved.append(entry["id"])
    return f"已入库 {len(saved)} 张：{', '.join(saved)}"


def preview_references(mode: str, color: str, category: str) -> tuple[list[str], str]:
    entries = load_index()
    result = match_reference_entries(entries, mode, color, category.strip(), limit=3)
    return result.file_paths, f"{result.status}: {result.message}"


async def generate_candidates(
    product_image: Any,
    product_name: str,
    mode: str,
    category: str,
    color: str,
    length_cm: float | None,
    style_note: str,
    manual_reference_images: list[Any] | None,
    dry_run: bool,
) -> tuple[list[str], list[tuple[str, str]], str]:
    if not product_image:
        return [], [], "请先上传商品原图。"
    if not dry_run:
        return [], [], "真实 API 调用已隔离，当前 UI 不会自动触发。请先使用 dry-run。"

    manual_paths = [_path_from_file(file) for file in manual_reference_images or []]
    result = await run_generation_pipeline(
        product_image_path=_path_from_file(product_image),
        mode=mode,
        category=category.strip(),
        color=color,
        length_cm=length_cm,
        style_note=style_note or None,
        product_name=product_name or None,
        manual_reference_paths=manual_paths,
    )
    candidate_gallery = [(candidate.image_path, candidate.model) for candidate in result.candidates]
    status = (
        f"生成完成：{len(candidate_gallery)} 张候选；"
        f"matcher={result.matcher_status}；output={result.output_dir}"
    )
    return result.reference_image_paths, candidate_gallery, status


def record_download(
    image_path: str,
    product_name: str,
    mode: str,
    color: str,
    category: str,
    model: str,
) -> str:
    if not image_path:
        return "请先在候选图中选择一张。"
    result = log_download(
        product_name=product_name or "未命名商品",
        mode=mode,
        color=color,
        category=category.strip(),
        model=model or "unknown",
        image_path=image_path,
    )
    if result["ok"]:
        return f"已记录下载：{Path(image_path).name}"
    return f"下载日志写入失败：{result['error']}"


def select_candidate(evt: gr.SelectData) -> tuple[str, str, str]:
    value = evt.value
    image_path = ""
    model = "unknown"
    if isinstance(value, (list, tuple)) and value:
        image_path = str(value[0])
        if len(value) > 1:
            model = str(value[1])
    elif isinstance(value, dict):
        image_path = str(
            value.get("image")
            or value.get("path")
            or value.get("name")
            or ""
        )
        model = str(value.get("caption") or value.get("label") or "unknown")
    if not image_path:
        return "", "unknown", "未能读取所选候选图路径。"
    return image_path, model, f"已选择候选图：{Path(image_path).name}（{model}）"


def build_app() -> gr.Blocks:
    with gr.Blocks(title="RockyZone 出图工作台", theme=APP_THEME, css=APP_CSS) as demo:
        with gr.Column(elem_classes=["rz-shell"]):
            gr.HTML(
                """
                <header class="rz-header">
                  <h1 class="rz-title">RockyZone 出图工作台</h1>
                  <div class="rz-subtitle">昭和日系饰品上新图生成工作流</div>
                </header>
                """
            )

            with gr.Tab("单次生成工作台"):
                with gr.Row(equal_height=False):
                    with gr.Column(scale=2, min_width=320):
                        with gr.Group(elem_classes=["rz-card"]):
                            gr.HTML('<h2 class="rz-section-title">商品与参数</h2>')
                            product_image = gr.Image(
                                label="商品原图",
                                type="filepath",
                                elem_classes=["rz-product-image"],
                                height=280,
                            )
                            product_name = gr.Textbox(label="商品名（任选）")
                            mode = gr.Radio(MODE_CHOICES, value="onbody", label="模式")
                            category = gr.Dropdown(
                                DEFAULT_CATEGORIES,
                                value="necklace",
                                allow_custom_value=True,
                                label="品类",
                            )
                            with gr.Row():
                                color = gr.Dropdown(COLOR_BUCKETS, value="紫", label="色系")
                                length_cm = gr.Number(label="长度(cm)", value=42, precision=1)
                            style_note = gr.Textbox(label="风格备注", lines=2)
                            with gr.Accordion("高级选项", open=False):
                                manual_references = gr.File(
                                    label="手动替换参考图",
                                    file_count="multiple",
                                    file_types=["image"],
                                )
                                dry_run = gr.Checkbox(label="试运行模拟模式", value=True)
                            generate_button = gr.Button(
                                "生成候选",
                                variant="primary",
                                size="lg",
                                elem_classes=["rz-primary"],
                            )

                    with gr.Column(scale=3, min_width=420):
                        with gr.Group(elem_classes=["rz-card"]):
                            gr.HTML('<h2 class="rz-section-title">参考与结果</h2>')
                            reference_gallery = gr.Gallery(
                                label="参考图预览",
                                columns=3,
                                rows=1,
                                height=150,
                                object_fit="cover",
                                elem_classes=["rz-reference-strip"],
                            )
                            reference_status = gr.Markdown(
                                value="参考图匹配状态会显示在这里。",
                                elem_classes=["rz-status"],
                            )
                            preview_button = gr.Button(
                                "刷新参考图",
                                variant="secondary",
                                size="sm",
                                elem_classes=["rz-secondary"],
                            )
                            candidate_gallery = gr.Gallery(
                                label="候选图",
                                columns=2,
                                height=560,
                                object_fit="cover",
                                elem_classes=["rz-candidate-gallery"],
                            )
                            generate_status = gr.Markdown(
                                value="生成状态：等待生成。",
                                elem_classes=["rz-status"],
                            )
                            with gr.Row():
                                regenerate_one_button = gr.Button(
                                    "单图重生",
                                    variant="secondary",
                                    size="sm",
                                    elem_classes=["rz-secondary"],
                                )
                                regenerate_all_button = gr.Button(
                                    "全部重生",
                                    variant="secondary",
                                    size="sm",
                                    elem_classes=["rz-secondary"],
                                )
                                download_button = gr.Button(
                                    "记录下载/采纳",
                                    variant="secondary",
                                    size="sm",
                                    elem_classes=["rz-secondary"],
                                )
                            selected_image_path = gr.Textbox(visible=False)
                            selected_model = gr.Textbox(value="mock-primary", visible=False)
                            download_status = gr.Markdown(
                                value="",
                                elem_classes=["rz-status"],
                            )

            with gr.Tab("风格库建库"):
                with gr.Column(elem_classes=["rz-library-wrap"]):
                    with gr.Group(elem_classes=["rz-library-card"]):
                        gr.HTML('<h2 class="rz-section-title">风格库建库</h2>')
                        library_images = gr.File(
                            label="历史满意图",
                            file_count="multiple",
                            file_types=["image"],
                        )
                        with gr.Row():
                            library_mode = gr.Radio(MODE_CHOICES, value="onbody", label="模式")
                            library_color = gr.Dropdown(COLOR_BUCKETS, value="紫", label="色系")
                        with gr.Row():
                            library_category = gr.Dropdown(
                                DEFAULT_CATEGORIES,
                                value="necklace",
                                allow_custom_value=True,
                                label="品类",
                            )
                            quality_score = gr.Slider(1, 5, value=5, step=1, label="质量分")
                        tags_text = gr.Textbox(label="自由标签", placeholder="琉璃, 重工, 昭和")
                        notes = gr.Textbox(label="备注", lines=2)
                        ingest_button = gr.Button(
                            "保存到风格库",
                            variant="primary",
                            elem_classes=["rz-primary"],
                        )
                        ingest_status = gr.Markdown(
                            value="",
                            elem_classes=["rz-status"],
                        )

        ingest_button.click(
            ingest_batch,
            inputs=[
                library_images,
                library_mode,
                library_color,
                library_category,
                quality_score,
                tags_text,
                notes,
            ],
            outputs=ingest_status,
        )
        preview_button.click(
            preview_references,
            inputs=[mode, color, category],
            outputs=[reference_gallery, reference_status],
        )
        generate_inputs = [
            product_image,
            product_name,
            mode,
            category,
            color,
            length_cm,
            style_note,
            manual_references,
            dry_run,
        ]
        generate_outputs = [
            reference_gallery,
            candidate_gallery,
            generate_status,
        ]
        generate_button.click(
            generate_candidates,
            inputs=generate_inputs,
            outputs=generate_outputs,
        )
        regenerate_one_button.click(
            generate_candidates,
            inputs=generate_inputs,
            outputs=generate_outputs,
        )
        regenerate_all_button.click(
            generate_candidates,
            inputs=generate_inputs,
            outputs=generate_outputs,
        )
        candidate_gallery.select(
            select_candidate,
            inputs=None,
            outputs=[selected_image_path, selected_model, download_status],
        )
        download_button.click(
            record_download,
            inputs=[selected_image_path, product_name, mode, color, category, selected_model],
            outputs=download_status,
        )

    return demo


if __name__ == "__main__":
    build_app().launch()
