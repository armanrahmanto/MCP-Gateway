package main

import "testing"

func TestConfig(t *testing.T) {
 base := map[string]string{"AUTH_ISSUER":"https://auth.example.invalid","AUTH_RESOURCE":"https://gateway.example.invalid/mcp"}
 get := func(k string) string { return base[k] }
 if c,err := loadConfig(get); err != nil || c.Listen != "127.0.0.1:8873" { t.Fatalf("valid config: %v",err) }
 for _,tc := range []struct{k,v string}{
  {"AUTH_ISSUER","http://auth.example.invalid"},
  {"AUTH_ISSUER","https://auth.example.invalid/"},
  {"AUTH_RESOURCE","https://gateway.example.invalid"},
  {"AUTH_RESOURCE","https://gateway.example.invalid/mcp?x=1"},
  {"AUTH_RESOURCE","https://user@gateway.example.invalid/mcp"},
  {"AUTH_LISTEN","0.0.0.0:8873"},
 } {
  old := base[tc.k]; base[tc.k]=tc.v
  if _,err := loadConfig(get); err == nil { t.Errorf("accepted invalid %s",tc.k) }
  base[tc.k]=old
 }
}
