package main

import (
 "errors"
 "net"
 "net/url"
 "strings"
)

type Config struct {
 Issuer string
 Resource string
 Listen string
}

func loadConfig(get func(string) string) (Config, error) {
 c := Config{get("AUTH_ISSUER"), get("AUTH_RESOURCE"), get("AUTH_LISTEN")}
 if c.Listen == "" { c.Listen = "127.0.0.1:8873" }
 for _, raw := range []string{c.Issuer,c.Resource} {
  u, err := url.Parse(raw)
  if err != nil || u.Scheme != "https" || u.Hostname() == "" || u.User != nil || u.RawQuery != "" || u.ForceQuery || u.Fragment != "" || strings.Contains(raw,"#") {
   return Config{}, errors.New("issuer and resource must be absolute HTTPS URLs without credentials, query or fragment")
  }
 }
 issuer,_ := url.Parse(c.Issuer)
 resource,_ := url.Parse(c.Resource)
 if issuer.Path != "" || resource.EscapedPath() != "/mcp" {
  return Config{}, errors.New("issuer must be origin without trailing slash; resource must end in /mcp")
 }
 host,port,err := net.SplitHostPort(c.Listen)
 if err != nil || host != "127.0.0.1" || port == "" {
  return Config{}, errors.New("listener must be IPv4 loopback")
 }
 return c,nil
}
