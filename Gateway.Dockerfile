FROM alpine:3.22
RUN apk add --no-cache iptables
COPY nat-gateway.sh /nat-gateway.sh
CMD ["sh", "/nat-gateway.sh"]
