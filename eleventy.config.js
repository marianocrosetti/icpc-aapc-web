import { EleventyHtmlBasePlugin } from "@11ty/eleventy";

export default function (eleventyConfig) {
	// Rewrites absolute URLs (/tap/, /uploads/...) when the site lives in a subfolder
	// (marianocrosetti.github.io/icpc-aapc-web/). With the custom domain, PATH_PREFIX is "/".
	eleventyConfig.addPlugin(EleventyHtmlBasePlugin);

	eleventyConfig.addPassthroughCopy("src/uploads");
	eleventyConfig.addPassthroughCopy("src/assets");
	eleventyConfig.addPassthroughCopy({ "src/assets/favicon.png": "favicon.png" });

	// Every page uses the base layout unless its front matter says otherwise.
	eleventyConfig.addGlobalData("layout", "base.njk");

	eleventyConfig.addFilter("year", () => new Date().getFullYear());
}

export const config = {
	dir: { input: "src", includes: "_includes", data: "_data", output: "_site" },
	markdownTemplateEngine: "njk",
	htmlTemplateEngine: "njk",
	pathPrefix: process.env.PATH_PREFIX || "/",
};
