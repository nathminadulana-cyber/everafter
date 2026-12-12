export const TEMPLATES = {
  "classic-wedding": {
    title: "Classic Romance",
    htmlPath: "wedding invitation 1/index.html",
    customizable: true,
    hasScrollAnim: false,
    fields: [
      { key: "partnerOne", label: "First partner's name", type: "text", selector: ".hero h1 .partner-one", required: true },
      { key: "partnerTwo", label: "Second partner's name", type: "text", selector: ".hero h1 .partner-two", required: true },
      { key: "date", label: "Wedding date", type: "text", selector: ".hero .date-line", required: true },
      { key: "venue", label: "Venue and location", type: "text", selector: ".hero .venue", required: true },
      { key: "coverImage", label: "Cover image", type: "image", selector: ".hero-slideshow img:first-child", required: false }
    ]
  },
  "kandyan-demo": {
    title: "Kandyan Blessings (static demo)",
    htmlPath: "wedding invitation 2/index.HTML",
    customizable: false,
    hasScrollAnim: false,
    fields: []
  },
  "watercolor-film": {
    title: "Watercolor Film (static demo)",
    htmlPath: "wedding invitation 3/index4.html",
    customizable: false,
    hasScrollAnim: true,
    fields: []
  }
};
