package main

import (
 "errors"
 "os"
 "path/filepath"
 "sync"
 "sync/atomic"
 "testing"
)

func TestStore(t *testing.T) {
 path:=filepath.Join(t.TempDir(),"private","auth.db")
 s,err:=openStore(path)
 if err!=nil { t.Fatal(err) }
 k,v:=[]byte("test"),[]byte("value")
 if err=s.Create(k,v); err!=nil { t.Fatal(err) }
 if err=s.Create(k,v); !errors.Is(err,ErrExists) { t.Fatalf("duplicate: %v",err) }
 if err=s.Close(); err!=nil { t.Fatal(err) }
 s,err=openStore(path)
 if err!=nil { t.Fatal(err) }
 defer s.Close()
 info,err:=os.Stat(path)
 if err!=nil || info.Mode().Perm()!=0600 { t.Fatal("unsafe database mode") }
 got,err:=s.Get(k)
 if err!=nil || string(got)!="value" { t.Fatalf("persistence: %s %v",got,err) }
 var wins atomic.Int32
 var wg sync.WaitGroup
 for i:=0;i<16;i++ {
  wg.Add(1)
  go func(){ defer wg.Done(); val,e:=s.Consume(k); if e==nil { if string(val)!="value" { t.Error("wrong value") }; wins.Add(1) } else if !errors.Is(e,ErrNotFound) { t.Error(e) } }()
 }
 wg.Wait()
 if wins.Load()!=1 { t.Fatalf("consume winners: %d",wins.Load()) }
 if _,err=s.Get(k); !errors.Is(err,ErrNotFound) { t.Fatal("record not consumed") }
 if err=s.Close(); err!=nil { t.Fatal(err) }
 if _,err=s.Get(k); err==nil { t.Fatal("closed store accepted read") }
}
