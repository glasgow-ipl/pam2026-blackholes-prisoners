// Elizabeth Boswell <el@0x03c0.com>
// Copyright (C) 2025 Elizabeth Boswell
//
// Redistribution and use in source and binary forms, with or without
// modification, are permitted provided that the following conditions are met:
//
// 1. Redistributions of source code must retain the above copyright notice,
//    this list of conditions and the following disclaimer.
//
// 2. Redistributions in binary form must reproduce the above copyright notice,
//    this list of conditions and the following disclaimer in the documentation
//    and/or other materials provided with the distribution.
//
// THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
// AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
// IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
// ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE
// LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
// CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
// SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
// INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
// CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
// ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
// POSSIBILITY OF SUCH DAMAGE.


use std::net::UdpSocket;
use simple_dns::*;
use std::env;
use rand::Rng;

fn query_hostname_arpa(target: &str) { 
    let mut rng = rand::rng();
    let id: u16 = rng.random::<u16>();
    let mut query = Packet::new_query(id);
    query.set_flags(PacketFlag::RECURSION_DESIRED);

    let question = Question::new(Name::new_unchecked("hostname.as112.arpa."), TYPE::TXT.into(), CLASS::IN.into(), false);
    query.questions.push(question);
    let mut bytes = [0u8; 1024];
    assert!(query.write_to(&mut &mut bytes[..]).is_ok());
    let bytes = query.build_bytes_vec().expect("couldn't build query vec");
    let socket = UdpSocket::bind("0.0.0.0:0").expect("Couldn't bind to address");
    socket.send_to(&bytes, format!("{target}:53")).expect("Couldn't send data");
}



fn main() {
    let args: Vec<String> = env::args().collect();
    query_hostname_arpa(&args[1]);
}
