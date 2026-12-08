# Production image for Railway: Caddy serving the static site in site/.
# Redirects, security headers and the 404 page are configured in Caddyfile.
FROM caddy:2-alpine

COPY Caddyfile /etc/caddy/Caddyfile
COPY site/ /srv/

# Config files for other hosts are not part of the public site.
RUN rm -f /srv/.htaccess /srv/vercel.json /srv/.vercelignore \
 && caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile

EXPOSE 8080
