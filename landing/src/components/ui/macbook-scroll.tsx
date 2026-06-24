"use client";
import React, { useEffect, useRef, useState } from "react";
import { motion, useScroll, useTransform } from "framer-motion";
import { cn } from "@/lib/utils";

export const MacbookScroll = ({
  src,
  showGradient,
  title,
  badge,
}: {
  src?: string;
  showGradient?: boolean;
  title?: string | React.ReactNode;
  badge?: React.ReactNode;
}) => {
  const ref = useRef<HTMLDivElement>(null);
  const { scrollYProgress } = useScroll({
    target: ref,
    offset: ["start start", "end start"],
  });

  const [isMobile, setIsMobile] = useState(false);

  useEffect(() => {
    if (window && window.innerWidth < 768) {
      setIsMobile(true);
    }
  }, []);

  const scaleX = useTransform(scrollYProgress, [0, 0.3], [1.2, isMobile ? 1 : 1.5]);
  const scaleY = useTransform(scrollYProgress, [0, 0.3], [0.6, isMobile ? 1 : 1.5]);
  const translate = useTransform(scrollYProgress, [0, 1], [0, 1500]);
  const rotate = useTransform(scrollYProgress, [0.1, 0.12, 0.3], [-28, -28, 0]);
  const textTransform = useTransform(scrollYProgress, [0, 0.3], [0, 100]);
  const textOpacity = useTransform(scrollYProgress, [0, 0.2], [1, 0]);

  return (
    <div
      ref={ref}
      className="flex min-h-[200vh] flex-col items-center justify-start py-0 [perspective:800px] md:py-80 overflow-hidden"
    >
      <motion.h2
        style={{ translateY: textTransform, opacity: textOpacity }}
        className="mb-20 text-center text-3xl font-bold dark:text-white"
      >
        {title || <span>Groundwork RAG</span>}
      </motion.h2>

      {badge && (
        <motion.div
          style={{ opacity: textOpacity }}
          className="mb-10"
        >
          {badge}
        </motion.div>
      )}

      {/* Lid */}
      <Lid src={src} scaleX={scaleX} scaleY={scaleY} rotate={rotate} translate={translate} />

      {/* Base area */}
      <div className="relative -z-10 h-[22rem] w-[32rem] overflow-hidden rounded-2xl bg-gray-200 dark:bg-[#272729]">
        <div className="relative h-10 w-full">
          <div className="absolute inset-x-0 mx-auto h-4 w-[80%] bg-[#050505]" />
        </div>
        <div className="relative flex">
          <div className="mx-auto h-full rounded-md">
            <Keypad />
          </div>
        </div>
        <Trackpad />
        <div className="absolute inset-x-0 bottom-0 mx-auto h-2 w-20 rounded-tl-3xl rounded-tr-3xl bg-gradient-to-t from-[#272729] to-[#050505]" />
        {showGradient && (
          <div className="absolute inset-x-0 bottom-0 z-50 h-40 w-full bg-gradient-to-t from-white via-white to-transparent dark:from-black dark:via-black"></div>
        )}
      </div>
    </div>
  );
};

export const Lid = ({
  scaleX,
  scaleY,
  rotate,
  translate,
  src,
}: {
  scaleX: any;
  scaleY: any;
  rotate: any;
  translate: any;
  src?: string;
}) => {
  return (
    <div className="relative [perspective:800px]">
      <div
        style={{
          transform: "perspective(800px) rotateX(-25deg) translateZ(0px)",
          transformOrigin: "bottom",
          transformStyle: "preserve-3d",
        }}
        className="relative h-[12rem] w-[32rem] rounded-2xl bg-[#010101] p-2"
      >
        <div
          style={{ boxShadow: "0px 2px 0px 2px var(--neutral-900) inset" }}
          className="absolute inset-0 flex items-center justify-center rounded-lg bg-[#010101]"
        >
          <span className="text-white">
            <GroundworkLogo />
          </span>
        </div>
      </div>
      <motion.div
        style={{
          scaleX: scaleX,
          scaleY: scaleY,
          rotateX: rotate,
          translateY: translate,
          transformStyle: "preserve-3d",
          transformOrigin: "top",
        }}
        className="absolute inset-0 h-96 w-[32rem] rounded-2xl bg-[#010101] p-2"
      >
        <div className="absolute inset-0 rounded-lg bg-[#272729]" />
        {src ? (
          <img
            src={src}
            alt="Groundwork RAG Assistant"
            className="absolute inset-0 h-full w-full rounded-lg object-cover object-left-top"
          />
        ) : (
          <div className="absolute inset-0 flex flex-col items-center justify-center rounded-lg bg-gradient-to-br from-violet-950 via-purple-900 to-indigo-950 p-8">
            <div className="text-3xl font-bold text-white mb-4">🏗️ Groundwork</div>
            <div className="space-y-2 text-left w-full max-w-sm">
              <ChatBubble role="user" text="How much does the Pro plan cost?" />
              <ChatBubble role="assistant" text="The Pro plan costs $29/month per user. It includes unlimited users, 100GB storage, priority email support, and full API access. [Source: product-docs.md]" />
              <ChatBubble role="user" text="What about annual discounts?" />
              <ChatBubble role="assistant" text="Annual billing saves 20%. Pro annual: $278/year per user. [Source: billing-faq.txt]" />
            </div>
          </div>
        )}
      </motion.div>
    </div>
  );
};

const ChatBubble = ({ role, text }: { role: string; text: string }) => (
  <div className={cn(
    "rounded-lg px-3 py-2 text-xs max-w-[85%]",
    role === "user"
      ? "ml-auto bg-purple-600 text-white"
      : "mr-auto bg-white/10 text-white/90 border border-white/20"
  )}>
    {text}
  </div>
);

export const Trackpad = () => (
  <div
    className="mx-auto my-1 h-32 w-[40%] rounded-xl"
    style={{ boxShadow: "0px 0px 1px 1px #00000020 inset" }}
  />
);

export const Keypad = () => {
  return (
    <div className="mx-1 h-full rounded-md bg-[#050505] p-1">
      <Row>
        <KBtn className="w-10 items-end justify-start pl-[4px] pb-[2px]"><span className="text-[5px]">esc</span></KBtn>
        {Array.from({ length: 12 }).map((_, i) => (
          <KBtn key={i}><span className="text-[5px]">F{i + 1}</span></KBtn>
        ))}
        <KBtn><span className="text-[5px]">⏻</span></KBtn>
      </Row>
      <Row>
        <KBtn><span className="text-[5px]">~</span></KBtn>
        {"1234567890".split("").map((k) => (<KBtn key={k}><span className="text-[5px]">{k}</span></KBtn>))}
        <KBtn><span className="text-[5px]">-</span></KBtn>
        <KBtn><span className="text-[5px]">=</span></KBtn>
        <KBtn className="w-10 items-end justify-end pr-[4px] pb-[2px]"><span className="text-[5px]">delete</span></KBtn>
      </Row>
      <Row>
        <KBtn className="w-10 items-end justify-start pl-[4px] pb-[2px]"><span className="text-[5px]">tab</span></KBtn>
        {"qwertyuiop".split("").map((k) => (<KBtn key={k}><span className="text-[5px]">{k}</span></KBtn>))}
        <KBtn><span className="text-[5px]">[</span></KBtn>
        <KBtn><span className="text-[5px]">]</span></KBtn>
        <KBtn><span className="text-[5px]">\</span></KBtn>
      </Row>
      <Row>
        <KBtn className="w-[2.8rem] items-end justify-start pl-[4px] pb-[2px]"><span className="text-[5px]">caps</span></KBtn>
        {"asdfghjkl".split("").map((k) => (<KBtn key={k}><span className="text-[5px]">{k}</span></KBtn>))}
        <KBtn><span className="text-[5px]">;</span></KBtn>
        <KBtn><span className="text-[5px]">&apos;</span></KBtn>
        <KBtn className="w-[2.85rem] items-end justify-end pr-[4px] pb-[2px]"><span className="text-[5px]">return</span></KBtn>
      </Row>
      <Row>
        <KBtn className="w-[3.65rem] items-end justify-start pl-[4px] pb-[2px]"><span className="text-[5px]">shift</span></KBtn>
        {"zxcvbnm".split("").map((k) => (<KBtn key={k}><span className="text-[5px]">{k}</span></KBtn>))}
        <KBtn><span className="text-[5px]">,</span></KBtn>
        <KBtn><span className="text-[5px]">.</span></KBtn>
        <KBtn><span className="text-[5px]">/</span></KBtn>
        <KBtn className="w-[3.65rem] items-end justify-end pr-[4px] pb-[2px]"><span className="text-[5px]">shift</span></KBtn>
      </Row>
      <Row>
        <KBtn className="w-8"><span className="text-[5px]">fn</span></KBtn>
        <KBtn className="w-8"><span className="text-[5px]">⌃</span></KBtn>
        <KBtn className="w-8"><span className="text-[5px]">⌥</span></KBtn>
        <KBtn className="w-[2.5rem]"><span className="text-[5px]">⌘</span></KBtn>
        <KBtn className="w-[5rem]"></KBtn>
        <KBtn className="w-[2.5rem]"><span className="text-[5px]">⌘</span></KBtn>
        <KBtn className="w-8"><span className="text-[5px]">⌥</span></KBtn>
        <KBtn className="w-8"><span className="text-[5px]">◀</span></KBtn>
        <div className="flex flex-col items-center justify-center gap-[1px]">
          <KBtn className="h-3 w-6"><span className="text-[4px]">▲</span></KBtn>
          <KBtn className="h-3 w-6"><span className="text-[4px]">▼</span></KBtn>
        </div>
        <KBtn className="w-8"><span className="text-[5px]">▶</span></KBtn>
      </Row>
    </div>
  );
};

export const KBtn = ({ className, children }: { className?: string; children?: React.ReactNode }) => (
  <div
    className={cn(
      "flex h-6 w-6 shrink-0 items-center justify-center rounded-[4px]",
      "bg-[#0A090D] shadow-[-1px_0px_1px_0px_#ffffff20_inset,1px_0px_1px_0px_#ffffff20_inset,0px_0px_1px_0px_#ffffff20_inset,0px_-1px_1px_0px_#ffffff50_inset,0px_1px_0px_0px_#00000080_inset]",
      className
    )}
  >
    {children}
  </div>
);

export const Row = ({ children }: { children: React.ReactNode }) => (
  <div className="mb-[2px] flex w-full shrink-0 gap-[2px]">{children}</div>
);

const GroundworkLogo = () => (
  <svg xmlns="http://www.w3.org/2000/svg" width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
    <path d="M3 9h18v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V9Z" />
    <path d="m3 9 2.45-4.9A2 2 0 0 1 7.24 3h9.52a2 2 0 0 1 1.8 1.1L21 9" />
    <path d="M12 3v6" />
  </svg>
);
