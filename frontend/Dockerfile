FROM nginx:alpine AS builder

WORKDIR /usr/share/nginx/html

COPY frontend/index.html .
COPY frontend/style.css .
COPY frontend/script.js .


############################
#Stage 2: runtime
############################

FROM nginx:alpine AS runtime

COPY --from=builder /usr/share/nginx/html /usr/share/nginx/html
COPY frontend/nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 5500

CMD ["nginx","-g","daemon off;"]
