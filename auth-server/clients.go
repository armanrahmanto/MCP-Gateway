package main

import (
 "crypto/rand"
 "crypto/sha256"
 "crypto/subtle"
 "encoding/base64"
 "encoding/json"
 "errors"
 "net/url"
 "strings"
)

type Client struct {
 ID string `json:"id"`
 RedirectURI string `json:"redirect_uri"`
 SecretHash []byte `json:"secret_hash"`
}

func randomCredential() (string,error) {
 b:=make([]byte,32)
 if _,err:=rand.Read(b);err!=nil { return "",err }
 return base64.RawURLEncoding.EncodeToString(b),nil
}

func registerClient(s *Store,redirect string) (Client,string,error) {
 u,err:=url.Parse(redirect)
 if err!=nil || u.Scheme!="https" || u.Hostname()=="" || u.User!=nil || strings.Contains(redirect,"#") || u.Opaque!="" {
  return Client{},"",errors.New("invalid HTTPS redirect URI")
 }
 id,err:=randomCredential()
 if err!=nil { return Client{},"",err }
 secret,err:=randomCredential()
 if err!=nil { return Client{},"",err }
 digest:=sha256.Sum256([]byte(secret))
 c:=Client{id,redirect,digest[:]}
 raw,err:=json.Marshal(c)
 if err!=nil { return Client{},"",err }
 if err=s.Create([]byte("client/"+id),raw);err!=nil { return Client{},"",err }
 return c,secret,nil
}

func getClient(s *Store,id string) (Client,error) {
 raw,err:=s.Get([]byte("client/"+id))
 if err!=nil { return Client{},err }
 var c Client
 if err=json.Unmarshal(raw,&c);err!=nil { return Client{},err }
 if c.ID!=id || len(c.SecretHash)!=sha256.Size || c.RedirectURI=="" { return Client{},errors.New("invalid client record") }
 return c,nil
}

func (c Client) authenticate(secret string) bool {
 digest:=sha256.Sum256([]byte(secret))
 return subtle.ConstantTimeCompare(c.SecretHash,digest[:])==1
}
func (c Client) allowsRedirect(uri string) bool { return uri==c.RedirectURI }
func (c Client) allowsScope(scope string) bool { return scope=="gateway.read" }
