package main

import (
 "bytes"
 "testing"
 "time"
)

func TestOperator(t *testing.T) {
 password:="synthetic-test-password"
 r,err:=passwordRecord(password)
 if err!=nil { t.Fatal(err) }
 r2,err:=passwordRecord(password)
 if err!=nil || bytes.Equal(r,r2) || bytes.Contains(r,[]byte(password)) { t.Fatal("invalid password storage",err) }
 a,err:=newOperatorAuth(r)
 if err!=nil { t.Fatal(err) }
 if !a.verify(password) { t.Fatal("valid password rejected") }
 if a.verify("wrong") { t.Fatal("wrong password accepted") }
 if a.verify(password) { t.Fatal("rate limit bypassed") }
 a.next=time.Now().Add(-time.Second)
 if !a.verify(password) || a.failures!=0 { t.Fatal("valid login did not reset limit") }
 if _,err=passwordRecord("short");err==nil { t.Fatal("short password accepted") }
 if _,err=newOperatorAuth([]byte("bad"));err==nil { t.Fatal("malformed credential accepted") }
}
